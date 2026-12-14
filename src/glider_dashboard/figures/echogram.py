"""Echogram figure: echosounder backscatter by time and depth for a single dive.

Shown when "Echogram" is selected in the "Profiles (latest dive)" picker. The
dashboard picks the latest dive that finished inside the time window
(``data.latest_dive(end)``). Keep the function's name and arguments as they
are, because app.py calls it as::

    make_echogram(data, dive_start, dive_end, depth_min, depth_max)

The data come from the echogram netCDF files (``*_echogram.nc``, anywhere in
the data folder, e.g. ``data/netcdf/``), which ``load_glider`` reads into
``data.echo``. Each ping of the EchoDroid has up to 20 range bins, 3 m apart,
starting at the glider.

Depth is cut into cells one range bin (3 m) tall, each ping fills one column
of cells with its Sv values, and cells without a value stay blank. It is drawn
with hvPlot as a QuadMesh, so Panel shows it as an interactive Bokeh plot (zoom,
pan, and a hover readout of time, depth and Sv), like the profiles next to
it, with time along the top edge as the profiles have their values. A
QuadMesh, unlike an Image, places each column at the ping's real time, even
though pings aren't evenly spaced.

Example:
    Preview this figure on its own, from the dashboard folder::

        $ python -m figures.echogram

The echogram's own settings are below; its height (``TALL_HEIGHT``) comes
from ``figures/constants.py`` so it matches the vertical profiles.

Attributes:
    ECHO_TICKS (list of float): Sv at the middle of each color band, in dB,
        weakest to strongest. Also the color bar's tick labels.
    ECHO_COLORS (list of str): One color per band, in the order of
        ``ECHO_TICKS``.
    ECHO_SV_LIMITS (tuple of float): Outer edges of the color scale, in dB:
        half a band (3 dB) beyond the first and last tick. Sv beyond either
        edge takes that end's color, so the scale is extended at both ends.
    SV_LABEL (str): color-bar label for Sv.
    TIME_FORMAT (str): Format of the time-axis labels: hours and minutes,
        24-hour time (``strftime`` codes).
    DATE_FORMAT (str): Format of the date shown above the first time label
        (month-day-year).
    COLORBAR_HEIGHT (int): Extra height, in pixels, for the color bar under
        the plot, so the plot itself is as tall as the profiles next to it.
    TOP_SPACE (int): Space above the echogram, in pixels. The date above the
        first time label is a little shorter than the profiles' axis titles,
        so this lines the top of the plot up with theirs.
"""
import hvplot.xarray  # noqa: F401  (adds .hvplot to xarray objects)
import numpy as np
import panel as pn
import xarray as xr
from bokeh.models import DatetimeTickFormatter
from figures.constants import TALL_HEIGHT
from figures.placeholder import placeholder
from figures.vertical_profile import depth_limits

# 7 color bands, 6 dB wide, centred on these values. The EchoDroid reports Sv
# in 8 levels (-73 to -31 dB in 6 dB steps), which fall on the band edges:
# -73 is drawn in the first color, -67 the second, ..., -37 and -31 the last.
ECHO_TICKS = [-70, -64, -58, -52, -46, -40, -34]
ECHO_COLORS = ["#275aa3", "#240cae", "#18ab6f", "#ffff2a", "#fc696c", "#ff1836", "#a53336"]
ECHO_SV_LIMITS = (-73, -31)           # band edges: 3 dB beyond the first and last tick
SV_LABEL = "Sv (dB re 1 m²/m³)"
TIME_FORMAT = "%H:%M"                 # e.g. 21:01 (24-hour, no seconds)
DATE_FORMAT = "%m-%d-%Y"              # e.g. 04-24-2025, above the first time label only
COLORBAR_HEIGHT = 71                  # pixels added below the plot for the color bar
TOP_SPACE = 6                         # pixels above, so the plot's top lines up with the profiles'


def bin_by_depth(echo, depth_min, depth_max):
    """Put each ping's Sv values into fixed depth cells, one range bin tall.

    Args:
        echo (xarray.Dataset): Echosounder data for one dive, with "sv" and
            "depth" on dimensions "time" (pings) and "bin" (range bins).
        depth_min (float): Shallowest depth to keep, in meters.
        depth_max (float): Deepest depth to keep, in meters.

    Returns:
        tuple: ``(grid, cell_depths)``. ``grid`` (numpy.ndarray) has one row
        per depth cell and one column per ping, holding Sv in dB, or NaN where
        the ping has no value. ``cell_depths`` (numpy.ndarray) is the depth of
        the middle of each row, in meters. Both are empty if no value is in
        the depth range.
    """
    sv = echo.sv.values                                        # (pings, bins)
    depth = echo.depth.values
    keep = ~np.isnan(sv) & (depth >= depth_min) & (depth <= depth_max)
    if not keep.any():
        return np.empty((0, 0)), np.empty(0)

    cell_size = float(np.nanmedian(np.diff(depth, axis=1)))    # 3 m: the range-bin spacing
    cell = np.floor(depth / cell_size)                         # depth cell of every value
    first, last = cell[keep].min(), cell[keep].max()
    grid = np.full((int(last - first) + 1, sv.shape[0]), np.nan)

    ping = np.broadcast_to(np.arange(sv.shape[0])[:, None], sv.shape)    # column of every value
    grid[(cell[keep] - first).astype(int), ping[keep]] = sv[keep]
    cell_depths = (np.arange(first, last + 1) + 0.5) * cell_size
    return grid, cell_depths


def time_labels():
    """Make a time-axis formatter: the time on every tick, the date on the first.

    Bokeh normally changes the label format with the zoom level (e.g. only
    hours and minutes) and drops leading zeros ("4-24-2025"). Here every tick
    shows ``TIME_FORMAT`` at any zoom, and Bokeh's "context" label (an extra
    line for one tick) puts the ``DATE_FORMAT`` date above the first one.

    Returns:
        bokeh.models.DatetimeTickFormatter: The formatter, for the time axis.
    """
    levels = ["microseconds", "milliseconds", "seconds", "minsec", "minutes",
              "hourmin", "hours", "days", "months", "years"]
    date = DatetimeTickFormatter(**{level: DATE_FORMAT for level in levels},
                                 strip_leading_zeros=False)
    return DatetimeTickFormatter(**{level: TIME_FORMAT for level in levels},
                                 strip_leading_zeros=False, context=date,
                                 context_which="start", context_location="above")


def use_time_labels(plot, element):
    """Put the ``time_labels`` formatter on the time axis (a HoloViews hook).

    Passing the formatter to hvPlot (``xformatter=``) isn't enough: HoloViews
    copies only its non-default settings onto Bokeh's own formatter, which
    keeps Bokeh's extra date label and leading-zero stripping. A hook runs
    after the Bokeh plot is built, so it can replace the formatter outright.

    Args:
        plot (holoviews.plotting.bokeh.ElementPlot): The HoloViews plot;
            ``plot.state`` is its Bokeh figure.
        element (holoviews.Element): The element being drawn (unused).

    Returns:
        None: The Bokeh figure's time axis is changed in place.
    """
    plot.state.xaxis.formatter = time_labels()


def make_echogram(data, dive_start, dive_end, depth_min, depth_max):
    """Plot the echosounder's Sv by time and depth for a single dive.

    The color scale is extended at both ends: Sv weaker or stronger than
    ``ECHO_SV_LIMITS`` takes the first or last color. Invalid inputs, no
    echogram files, or no pings in the depth range give a placeholder box
    with a message instead of a plot.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        dive_start (pandas.Timestamp): Start of the dive to plot.
        dive_end (pandas.Timestamp): End of the dive to plot.
        depth_min (float): Shallowest depth to show, in meters.
        depth_max (float): Deepest depth to show, in meters.

    Returns:
        panel.Column or panel.pane.Markdown: The echogram (an hvPlot plot
        with its color bar underneath) in a Column, or a placeholder box if
        there is nothing to plot.
    """
    if depth_min > depth_max:
        return placeholder("Echogram", "Start depth must be shallower than end depth.",
                           height=TALL_HEIGHT)
    if data.echo is None:
        return placeholder("Echogram", "No echogram files found. Put the *_echogram.nc files "
                           "in the data folder (e.g. data/netcdf/).", height=TALL_HEIGHT)

    echo = data.window(dive_start, dive_end).echo
    grid, cell_depths = bin_by_depth(echo, depth_min, depth_max)
    if grid.size == 0:
        return placeholder("Echogram",
                           f"No echosounder data between {depth_min:g} and {depth_max:g} m on "
                           f"the dive {dive_start:%b %d %H:%M}–{dive_end:%H:%M}.",
                           height=TALL_HEIGHT)

    sv = xr.DataArray(grid, name="Sv", dims=("depth", "time"),
                      coords={"depth": cell_depths, "time": echo.time.values})

    echogram = sv.hvplot.quadmesh(
        x="time", y="depth", cmap=ECHO_COLORS, clim=ECHO_SV_LIMITS,
        flip_yaxis=True,                         # surface at the top
        ylim=depth_limits(data, dive_start, dive_end, depth_min, depth_max),   # same as the profiles
        xlabel="", ylabel="Depth (m)",           # no time-axis title: the labels show the date
        clabel=SV_LABEL, height=TALL_HEIGHT + COLORBAR_HEIGHT, responsive=True,
    ).opts(
        xaxis="top",                                # time along the top, like the profiles
        colorbar_position="bottom",                 # full width for the plot, like the profiles
        colorbar_opts={"background_fill_alpha": 0}, # no white box behind the colorbar
        cticks=ECHO_TICKS,                          # color-bar labels at the band centres
        clipping_colors={"min": ECHO_COLORS[0], "max": ECHO_COLORS[-1],    # extend both ends
                         "NaN": "transparent"},     # cells without a value stay blank
        hooks=[use_time_labels],
    )
    # In a Column, the profile grid doesn't line up this plot's edges with the
    # profiles', so the color bar's room isn't taken from their plots too.
    return pn.Column(echogram, margin=(TOP_SPACE, 0, 0, 0))


if __name__ == "__main__":
    # Not figures.preview: that passes a time window, and this figure needs a dive.
    from figures.constants import DATA_DIR, DEPLOY_START
    from glider_data import load_glider

    data = load_glider(DATA_DIR, start=DEPLOY_START)
    dive_start, dive_end = data.latest_dive()
    if data.echo is not None and data.echo.sizes["time"] > 0:
        # the latest dive may have no echogram, so show the dive with the last ping
        dives = data.dives()
        last = dives[dives.end >= data.echo.time.values[-1]].iloc[0]
        dive_start, dive_end = last.start, last.end
    figure = make_echogram(data, dive_start, dive_end, 0, 400)
    pn.Column(f"## Preview: Echogram ({dive_start:%b %d %H:%M})", figure).show(title="Preview: Echogram")
