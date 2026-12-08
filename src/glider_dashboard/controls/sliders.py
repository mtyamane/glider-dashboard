"""
Sliders for the dashboard sidebar.

    time_slider  = make_time_slider(data)    # picks start and end times
    depth_slider = make_depth_slider(data)   # picks a depth range for the heatmaps

Both are built from the data so their ranges always match what was loaded.
"""
import numpy as np
import pandas as pd
import panel as pn


def make_time_slider(data):
    """A slider covering the whole deployment, in one-hour steps."""
    first = pd.Timestamp(data.eng.time.values[0]).floor("h")
    last = pd.Timestamp(data.eng.time.values[-1]).ceil("h")
    return pn.widgets.DatetimeRangeSlider(
        name="Time",
        start=first, end=last,
        value=(first, last),
        step=60 * 60 * 1000,          # one hour, in milliseconds
    )

def make_depth_slider(data):
    """A slider from the surface to the deepest sample, in 5 m steps."""
    deepest = float(np.ceil(data.sci.depth.max() / 10) * 10)
    return pn.widgets.RangeSlider(
        name="Depth (m)",
        start=0, end=deepest,
        value=(0, deepest),
        step=5,
    )
