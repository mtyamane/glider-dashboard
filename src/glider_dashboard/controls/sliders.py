"""Sliders for the dashboard sidebar.

Example:
    In app.py::

        time_slider = make_time_slider(data)     # picks start and end times
        depth_slider = make_depth_slider(data)   # picks a depth range
"""
import numpy as np
import pandas as pd
import panel as pn


def make_time_slider(data):
    """Create a time-window slider covering the whole deployment.

    The slider runs from the first engineering record, rounded down to the
    hour, to the last one, rounded up, in one-hour steps. It starts with the
    whole deployment selected.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        panel.widgets.DatetimeRangeSlider: The slider. Its ``value`` (and
        ``value_throttled``, once released) is a (start, end) pair of times.
    """
    first = pd.Timestamp(data.eng.time.values[0]).floor("h")
    last = pd.Timestamp(data.eng.time.values[-1]).ceil("h")
    return pn.widgets.DatetimeRangeSlider(
        name="Time",
        start=first, end=last,
        value=(first, last),
        step=60 * 60 * 1000,          # one hour, in milliseconds
    )

def make_depth_slider(data):
    """Create a depth-range slider from the surface to the deepest sample.

    The deepest science sample is rounded up to the next 10 m. The slider
    moves in 5 m steps and starts with the full range selected.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        panel.widgets.RangeSlider: The slider. Its ``value`` (and
        ``value_throttled``, once released) is a (shallowest, deepest) pair
        of depths in meters.
    """
    deepest = float(np.ceil(data.sci.depth.max() / 10) * 10)
    return pn.widgets.RangeSlider(
        name="Depth (m)",
        start=0, end=deepest,
        value=(0, deepest),
        step=5,
    )
