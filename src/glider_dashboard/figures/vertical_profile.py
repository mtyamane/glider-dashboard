"""Vertical profile figure.

One variable against depth for a single dive. The dashboard picks the latest
dive that finished inside the time window (``data.latest_dive(end)``), so
moving the end of the time slider steps back through earlier dives. It calls
``make_profile`` once for each variable selected in the "Profiles (latest dive)"
picker. Keep the function's name and arguments as they are, because app.py
calls it as::

    make_profile(data, variable, dive_start, dive_end, depth_min, depth_max)

Sizes and colors come from ``figures/constants.py``.

Example:
    Preview this figure on its own, from the dashboard folder::

        $ python -m figures.vertical_profile
"""
import sys
from pathlib import Path

import hvplot.pandas  # noqa: F401  (adds .hvplot to DataFrames)
import panel as pn  # noqa: F401

from controls.variables import common_name, label
from figures.constants import POINT_SIZE, LINE_COLOR, LINE_WIDTH, TALL_HEIGHT
from figures.placeholder import placeholder


def valid_inputs(data, variable, depth_min, depth_max):
    """Check the inputs before drawing anything.

    Checks that the variable exists in the science or engineering data and
    that the depth range is in order.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        variable (str): Data name of the variable to plot, e.g.
            "sci_water_temp".
        depth_min (float): Shallowest depth to show, in meters.
        depth_max (float): Deepest depth to show, in meters.

    Returns:
        str: One line per problem found, or an empty string if the inputs
        are fine.
    """
    results = ""
    if variable not in data.sci and variable not in data.eng:
        results += f"Missing key: {variable}\n"
    if depth_min > depth_max:
        results += "Start depth must be shallower than end depth.\n"
    return results


def make_profile(data, variable, dive_start, dive_end, depth_min, depth_max):
    """Plot one variable against depth for a single dive.

    The line follows the samples in time order (the path the glider took),
    with a dot at each sample. The surface is at the top and the value axis
    along the top edge, as is usual for ocean profiles. Invalid inputs, or no
    values in the depth range, give a placeholder box with a message instead
    of a plot.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        variable (str): Data name of one variable, e.g. "sci_water_temp".
        dive_start (pandas.Timestamp): Start of the dive to plot.
        dive_end (pandas.Timestamp): End of the dive to plot.
        depth_min (float): Shallowest depth to show, in meters.
        depth_max (float): Deepest depth to show, in meters.

    Returns:
        holoviews.Overlay or panel.pane.Markdown: The line and dots as one
        hvPlot plot, or a placeholder box if there is nothing to plot.
    """
    qc = valid_inputs(data, variable, depth_min, depth_max)
    if qc != "":
        return placeholder(f"Profile: {common_name(variable)}", qc, height=TALL_HEIGHT)

    dive = data.window(dive_start, dive_end).get(variable)
    df = dive.to_dataframe().dropna(subset=[variable, "depth"])
    df = df[(df.depth >= depth_min) & (df.depth <= depth_max)]
    if df.empty:
        return placeholder(f"Profile: {common_name(variable)}",
                           f"No values between {depth_min:g} and {depth_max:g} m on the dive "
                           f"{dive_start:%b %d %H:%M}–{dive_end:%H:%M}.",
                           height=TALL_HEIGHT)

    df = df.sort_index().reset_index()
    common = {"x": variable, "y": "depth", "flip_yaxis": True,
                  "xlabel": label(variable, data), "ylabel": "Depth (m)",
                  "height": TALL_HEIGHT, "responsive": True}
    line = df.hvplot.line(color=LINE_COLOR, line_width=LINE_WIDTH, **common)
    dots = df.hvplot.scatter(color=LINE_COLOR, size=POINT_SIZE, hover_cols=["time"], **common)

    return (line * dots).opts(xaxis="top")


if __name__ == "__main__":
    from figures.preview import load_preview_data, show
    data = load_preview_data()
    dive_start, dive_end = data.latest_dive()
    show(make_profile(data, "sci_water_temp", dive_start, dive_end, 0, 400), "Profile")