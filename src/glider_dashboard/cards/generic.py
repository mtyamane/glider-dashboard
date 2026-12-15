"""
Shared pieces for the summary and most-recent-data cards: the card itself,
its status colours, and a few small calculations both sections use.
"""
import numpy as np
import pandas as pd
import panel as pn

BATTERY_CAPACITY_AH = 550      # nominal (f_coulomb_battery_capacity in .dbd files)

COLORS = {
    "ok": "#38a169",      # green
    "warn": "#dd8b00",    # amber
    "bad": "#c53030",     # red
    "info": "#2b6cb0",    # blue: no judgement, just information
    "done": "#718096",    # grey: deployment over
}
GAUGE_BANDS = [(0.2, "#c53030"), (0.4, "#dd8b00"), (1.0, "#38a169")]   # red, amber, green
CARD_HEIGHT = 108
VALUE_SIZE = "20pt"

def card(title, value, format="{value}", detail="", color="currentcolor"):
    """Make a Panel Card titled with the card's name, holding its value.

    Numbers are shown by ``pn.indicators.Number`` using ``format``; anything
    else (text, a time already written out) by ``pn.indicators.String``.

    Example:
        A card with and without its detail line (to remove a card's detail
        line, delete the ``detail=...`` argument where the card is made)::

            card("Battery", 14.27, "{value:.2f} V", detail="24 h median")
            card("Battery", 14.27, "{value:.2f} V")

    Args:
        title (str): The card's name, shown in its header, e.g. "Battery".
        value (float or int or str): The value. None or NaN shows "—".
        format (str): How to show a number, e.g. ``"{value:.2f} V"``.
            Ignored for text. Defaults to ``"{value}"``.
        detail (str): A line of small grey text under the value. Defaults to
            "" (no line).
        color (str): Colour of the value. Defaults to "currentcolor", the
            page's text color, so values are dark in light mode and light in
            dark mode; only the vacuum and leak card uses another color.

    Returns:
        panel.Card: The card, ``CARD_HEIGHT`` pixels tall.
    """
    style = {"font_size": VALUE_SIZE, "title_size": "0pt", "default_color": color, "margin": (0, 10)}
    if value is None or (isinstance(value, float) and np.isnan(value)):
        shown = pn.indicators.String(name="", value="—", **style)
    elif isinstance(value, (int, float, np.number)):
        shown = pn.indicators.Number(name="", value=float(value), format=format, **style)
    else:
        shown = pn.indicators.String(name="", value=str(value), **style)
    objects = [shown]
    if detail:
        objects.append(pn.pane.HTML(f'<div style="font-size: 12px; color: #666;">{detail}</div>',
                                    margin=(0, 10)))
    return pn.Card(*objects, title=title, collapsible=False, height=CARD_HEIGHT, margin=4,
                    header_background="var(--accent-fill-rest)",   # the template's accent colour
                    header_color="white")
def page_is_dark():
    """Tell whether the dashboard is shown in dark mode.

    The template's light/dark switch reloads the page with ``?theme=dark``
    in its address, which Panel passes to the app as a session argument.

    Returns:
        bool: True in dark mode.
    """
    theme = pn.state.session_args.get("theme")
    return bool(theme) and theme[0].decode() == "dark"


def battery_left(data):
    """Compute how much battery charge is left from the coulomb counter.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        float or None: Charge left as a percentage of ``BATTERY_CAPACITY_AH``,
        or None if there are no coulomb-counter readings.
    """
    used = data.eng.m_coulomb_amphr_total.dropna("time")
    if used.size == 0:
        return None
    return 100 * (BATTERY_CAPACITY_AH - float(used[-1])) / BATTERY_CAPACITY_AH


def battery_gauge(data, title="Battery left"):
    """Make a dial of the battery charge left, with a switch between % and Ah.

    The dial starts in percent of ``BATTERY_CAPACITY_AH``. The ``%`` / ``Ah``
    switch above it changes the dial to amp-hours (0 to the capacity) and
    back; the colour bands stay at the same fractions of the dial.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
            The dial shows the charge left at the time of its newest data.
        title (str): Label in the middle of the dial. Defaults to
            "Battery left".

    Returns:
        panel.Column or panel.pane.HTML: The switch above the dial, or a
        short note if there are no coulomb-counter readings.
    """
    percent = battery_left(data)
    if percent is None:
        return pn.pane.HTML('<div style="color: #666;">No battery (coulomb counter) data.</div>')
    amp_hours = BATTERY_CAPACITY_AH * percent / 100

    text = "#e6e6e6" if page_is_dark() else "#333333"   # ECharts can't follow the page's colours
    gauge = pn.indicators.Gauge(
        name=title, value=round(percent), bounds=(0, 100),
        format="{value} %",                  # ECharts' own placeholder, not a Python format
        colors=GAUGE_BANDS, height=260, width=300, align="center",
        custom_opts={"title": {"color": text}, "detail": {"color": text}, "axisLabel": {"color": text}},
    )
    units = pn.widgets.RadioButtonGroup(   # "primary" buttons use the template's accent colour
        options=["%", "Ah"], value="%", width=90, align="center",
        button_type="primary", button_style="outline",
    )
    def show_units(event):
        """Switch the dial between percent and amp-hours.

        Args:
            event (param.parameterized.Event): The switch's change;
                ``event.new`` is "%" or "Ah".

        Returns:
            None: The dial is updated in place.
        """
        # The value must always be inside the dial's bounds, so the order matters:
        # widen the bounds before a bigger value, and narrow them after a smaller one.
        if event.new == "Ah":
            gauge.bounds = (0, BATTERY_CAPACITY_AH)
            gauge.param.update(value=round(amp_hours), format="{value} Ah")
        else:
            gauge.param.update(value=round(percent), format="{value} %")
            gauge.bounds = (0, 100)

    units.param.watch(show_units, "value")
    return pn.Column(units, gauge, align="center")

def latest(data, name):
    """Find the most recent value of a variable.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        name (str): The variable's original name, e.g. "m_vacuum".

    Returns:
        tuple: ``(value, time)``: the newest non-missing value (float) and
        when it was logged (pandas.Timestamp), or ``(None, None)`` if the
        variable has no values.
    """
    series = data.get(name).dropna("time")
    if series.size == 0:
        return None, None
    return float(series[-1]), pd.Timestamp(series.time.values[-1])


def now_or_clock(now):
    """Get the time to measure ages from.

    Args:
        now (str or pandas.Timestamp or None): The time to use; None means
            the real clock.

    Returns:
        pandas.Timestamp: ``now``, or the current UTC time (without a time
        zone, like the glider's times) if ``now`` is None.
    """
    if now is not None:
        return pd.Timestamp(now)
    return pd.Timestamp.now(tz="UTC").tz_localize(None)


def gps_fixes(data):
    """List the glider's GPS fixes.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        pandas.DataFrame: One row per fix, in time order, with columns
        "time", "lat" and "lon" (decimal degrees).
    """
    # dropna only on the positions: depth is missing at the surface, where every fix is taken
    fixes = data.eng[["m_gps_lat", "m_gps_lon"]].to_dataframe().dropna(subset=["m_gps_lat", "m_gps_lon"])
    return pd.DataFrame({"time": fixes.index, "lat": fixes.m_gps_lat.values, "lon": fixes.m_gps_lon.values})


def surfacing_times(data):
    """Find when each surfacing started.

    GPS fixes more than 30 minutes apart belong to different surfacings.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        pandas.Series: The time of the first fix of each surfacing, in
        time order.
    """
    times = gps_fixes(data).time
    new_surfacing = times.diff() > pd.Timedelta("30min")
    new_surfacing.iloc[0:1] = True
    return times[new_surfacing].reset_index(drop=True)


def distance_km(lat1, lon1, lat2, lon2):
    """Measure the great-circle distance between points.

    Works on single values or on arrays of the same length (one distance per
    pair of points).

    Args:
        lat1 (float or numpy.ndarray): Latitude of the first point(s), degrees.
        lon1 (float or numpy.ndarray): Longitude of the first point(s), degrees.
        lat2 (float or numpy.ndarray): Latitude of the second point(s), degrees.
        lon2 (float or numpy.ndarray): Longitude of the second point(s), degrees.

    Returns:
        float or numpy.ndarray: Distance in kilometers, on a sphere of radius
        6371 km.
    """
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371.0 * 2 * np.arcsin(np.sqrt(a))


def bearing_deg(lat1, lon1, lat2, lon2):
    """Find the compass bearing from one point to another.

    Args:
        lat1 (float): Latitude of the starting point, degrees.
        lon1 (float): Longitude of the starting point, degrees.
        lat2 (float): Latitude of the destination, degrees.
        lon2 (float): Longitude of the destination, degrees.

    Returns:
        float: Bearing in degrees, 0 to 360 (0 = north, 90 = east).
    """
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    x = np.sin(lon2 - lon1) * np.cos(lat2)
    y = np.cos(lat1) * np.sin(lat2) - np.sin(lat1) * np.cos(lat2) * np.cos(lon2 - lon1)
    return float(np.degrees(np.arctan2(x, y)) % 360)


def hours(timedelta):
    """Convert a time difference to hours.

    Args:
        timedelta (pandas.Timedelta): The time difference.

    Returns:
        float: The difference in hours.
    """
    return timedelta.total_seconds() / 3600
