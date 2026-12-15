"""Current status cards.

The cards use the newest data they are given: app.py passes all of it or,
when the end of the time slider is moved back, only the data up to that
time. The section is six cards (last contact, next surfacing, position,
mission, battery and vacuum/leak) above a dial of the battery left at that
time. Only the vacuum and leak value is colored: green when it is fine, red
when it isn't.

Each card is one function that returns ``card(title, value, format, detail)``
(see ``cards.common.card``). To add a card, write a function and add it to
``recent_cards()`` at the bottom. To drop a card's detail line, delete its
``detail=...`` argument.

Attributes:
    THRESHOLDS (dict): Example warning levels for the vacuum and leak card;
        set these for your glider. "vacuum_inhg" (low, high): the vacuum's
        safe range; "leak_volts": leak detectors read below this when wet
        (about 2.5 V when dry).
"""
import numpy as np
import pandas as pd
import panel as pn
from cards.generic import (
    COLORS,
    battery_gauge,
    bearing_deg,
    card,
    distance_km,
    gps_fixes,
    hours,
    latest,
    now_or_clock,
    surfacing_times,
)

# Example warning levels
THRESHOLDS = {
    "vacuum_inhg": (6.0, 10.5),    # green between these, red outside
    "leak_volts": 2.3,             # red below this (about 2.5 V when dry)
}


def last_contact_card(data, now, recovered):
    """Make the "Last contact" card.

    When the most recent data arrived.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        now (str or pandas.Timestamp or None): The time to measure from;
            None means the real clock (see ``now_or_clock``).
        recovered (bool): True once the deployment is over; the detail line
            then says so instead of how long ago the data arrived.

    Returns:
        panel.Card: The card (see ``cards.common.card``).
    """
    last = pd.Timestamp(data.eng.time.values[-1])
    if recovered:
        return card("Last contact", f"{last:%b %d %H:%M}", detail="glider recovered")
    age = hours(now_or_clock(now) - last)
    age_text = f"{age:.1f} h ago" if age < 48 else f"{age / 24:.0f} days ago"
    return card("Last Contact", f"{last:%b %d %H:%M}", detail=f"{age_text}")


def next_surfacing_card(data, now, recovered):
    """Make the "Next surfacing" card.

    The time is the last surfacing plus the median gap between the last few
    surfacings.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        now (str or pandas.Timestamp or None): The time to measure from;
            None means the real clock (see ``now_or_clock``).
        recovered (bool): True once the deployment is over.

    Returns:
        panel.Card: The card (see ``cards.common.card``). Shows "—" once
        recovered or before three surfacings.
    """
    starts = surfacing_times(data)
    if recovered or len(starts) < 3:
        return card("Next surfacing", None,
                    detail="deployment ended" if recovered else "not enough surfacings to predict")
    interval = starts.diff().tail(5).median()          # typical time between recent surfacings
    expected = starts.iloc[-1] + interval
    late = hours(now_or_clock(now) - expected)
    if late <= 0:
        detail = f"in {-late:.1f} h"
    else:
        detail = f"overdue by {late:.1f} h"
    return card("Next Surfacing", f"{expected:%H:%M} UTC", detail=detail)


def position_text(lat, lon):
    """Write a position in degrees with its hemispheres, e.g. "58.526°N 148.210°W".

    Args:
        lat (float): Latitude, decimal degrees (negative south).
        lon (float): Longitude, decimal degrees (negative west).

    Returns:
        str: The position, to 3 decimal places (about 100 m).
    """
    return f"{abs(lat):.3f}°{'N' if lat >= 0 else 'S'} {abs(lon):.3f}°{'E' if lon >= 0 else 'W'}"


def last_position_card(data):
    """Make the "Last position" card: the latest GPS fix.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        panel.Card: The card (see ``cards.common.card``).
    """
    fixes = gps_fixes(data)
    if fixes.empty:
        return card("Last position", None, detail="no GPS fix yet")
    last = fixes.iloc[-1]
    return card("Last position", position_text(last.lat, last.lon))


def next_waypoint_card(data):
    """Make the "Next waypoint" card: where the glider is heading.

    The waypoint is the latest one set (``c_wpt_lat`` / ``c_wpt_lon``; 0 means
    none). The detail line gives its distance and bearing from the last GPS fix.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        panel.Card: The card (see ``cards.common.card``).
    """
    wpt = data.eng[["c_wpt_lat", "c_wpt_lon"]].to_dataframe().dropna(subset=["c_wpt_lat", "c_wpt_lon"])
    wpt = wpt[(wpt.c_wpt_lat != 0) & (wpt.c_wpt_lon != 0)]          # 0 means "no waypoint set"
    if wpt.empty:
        return card("Next waypoint", None, detail="no waypoint set")
    wlat, wlon = wpt.c_wpt_lat.iloc[-1], wpt.c_wpt_lon.iloc[-1]
    fixes = gps_fixes(data)
    if fixes.empty:
        return card("Next waypoint", position_text(wlat, wlon))
    lat, lon = fixes.lat.iloc[-1], fixes.lon.iloc[-1]
    return card("Next waypoint", position_text(wlat, wlon),
                detail=f"{distance_km(lat, lon, wlat, wlon):.1f} km away, "
                       f"bearing {bearing_deg(lat, lon, wlat, wlon):.0f}°")


def mission_card(data, recovered):
    """Make the "Mission" card.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        recovered (bool): True once the deployment is over.

    Returns:
        panel.Card: The card (see ``cards.common.card``).
    """
    if data.missions is None or data.missions.empty:
        return card("Mission", None)
    last = pd.Timestamp(data.eng.time.values[-1])
    started = data.missions[data.missions.start <= last]   # not missions started after the data ends
    if started.empty:
        return card("Mission", None)
    current = started.iloc[-1]
    detail = "final mission" if recovered else f"since {current.start:%b %d %H:%M}"
    return card("Mission", current.mission.replace(".mi", ""), detail=detail)


def battery_card(data):
    """Make the "Battery" voltage card.

    The voltage shown is the median over the last 24 hours of data.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        panel.Card: The card (see ``cards.common.card``).
    """
    volts = data.eng.m_battery.dropna("time")
    if volts.size == 0:
        return card("Battery", None, detail="no battery data yet")
    last_day = volts.sel(time=slice(volts.time.values[-1] - np.timedelta64(24, "h"), None))
    detail = "24 h median"
    ah = data.eng.m_coulomb_amphr_total.dropna("time")
    if ah.size:
        ah_day = ah.sel(time=slice(ah.time.values[-1] - np.timedelta64(24, "h"), None))
        detail += f" · {float(ah_day[-1] - ah_day[0]):.1f} Ah used in 24 h"
    return card("Battery", float(last_day.median()), "{value:.2f} V", detail=detail)


def vacuum_card(data):
    """Make the "Vacuum and leak" card.

    The one colored value: green, or red if the vacuum is outside
    ``THRESHOLDS["vacuum_inhg"]`` or either leak detector reads below
    ``THRESHOLDS["leak_volts"]``.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        panel.Card: The card (see ``cards.common.card``).
    """
    vacuum, _ = latest(data, "m_vacuum")
    if vacuum is None:
        return card("Vacuum and leak", None, detail="no vacuum data yet")
    leaks = [v for v in (latest(data, "m_leakdetect_voltage")[0],
                         latest(data, "m_leakdetect_voltage_forward")[0]) if v is not None]
    low, high = THRESHOLDS["vacuum_inhg"]
    leaking = any(v < THRESHOLDS["leak_volts"] for v in leaks)
    color = COLORS["ok"] if low < vacuum < high and not leaking else COLORS["bad"]
    detail = "leak detect " + " / ".join(f"{v:.2f}" for v in leaks) + " V" if leaks else "no leak data"
    return card("Vacuum and leak", vacuum, "{value:.2f} inHg", detail=detail, color=color)


def status_cards(data, now=None, recovered=False, ncols=2):
    """Make the current status section.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
            app.py passes only the data up to the end of the time slider when
            that end is moved back.
        now (str or pandas.Timestamp or None): The time to measure ages
            from, e.g. for "last contact 2.5 h ago". None means the real
            clock. Defaults to None.
        recovered (bool): True once the deployment is over: nothing is then
            measured against now. Defaults to False.
        ncols (int): Cards per row. Defaults to 2.

    Returns:
        panel.Column: The cards, ``ncols`` to a row, with a dial of the
        battery left (at the time of the newest data) below.
    """
    cards = pn.GridBox(
        last_contact_card(data, now, recovered),
        mission_card(data, recovered),
        last_position_card(data),
        next_waypoint_card(data),
        battery_card(data),
        vacuum_card(data),
        ncols=ncols,
    )
    return pn.Column(cards, battery_gauge(data, "Battery Left"))
