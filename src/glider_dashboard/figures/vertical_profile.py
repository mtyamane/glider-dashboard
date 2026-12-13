"""
PROFILE FIGURE (latest dive)
============================

Signature (fixed: app.py calls exactly this, so don't rename it or change the arguments):

    make_profile(data, variable, dive_start, dive_end, depth_min, depth_max)  ->  anything Panel can display

    data        GliderData from glider_data.load_glider
    variable    data name of ONE variable, e.g. "sci_water_temp"
    dive_start  pandas.Timestamp, start of the dive to plot
    dive_end    pandas.Timestamp, end of the dive to plot
    depth_min   float, shallowest depth to show (m)
    depth_max   float, deepest depth to show (m)

The dashboard picks the latest dive that finished inside the time window
(data.latest_dive(end)), so moving the end of the time slider steps back
through earlier dives. It calls this once per variable selected in the
"Profiles (latest dive)" picker.

Preview on its own, from the dashboard folder:   python -m figures.vertical_profile
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # find the dashboard folder's modules when run directly

import hvplot.pandas                                     # noqa: E402, F401  (adds .hvplot to DataFrames)
import panel as pn                                       # noqa: E402, F401

from controls.variables import common_name, label        # noqa: E402
from figures.placeholder import placeholder              # noqa: E402

PROFILE_HEIGHT = 480     # same height as the T–S diagram, which sits in the same row
LINE_COLOR = "#000000"


def valid_inputs(data, variable, depth_min, depth_max):
    """Basic input quality control: returns a message, or '' if everything is fine."""
    results = ""
    if variable not in data.sci and variable not in data.eng:
        results += f"Missing key: {variable}\n"
    if depth_min > depth_max:
        results += "Start depth must be shallower than end depth.\n"
    return results


def make_profile(data, variable, dive_start, dive_end, depth_min, depth_max):
    """One variable against depth for a single dive, with the surface at the top."""
    qc = valid_inputs(data, variable, depth_min, depth_max)
    if qc != "":
        return placeholder(f"Profile: {common_name(variable)}", qc, height=PROFILE_HEIGHT)

    dive = data.window(dive_start, dive_end).get(variable)
    df = dive.to_dataframe().dropna(subset=[variable, "depth"])
    df = df[(df.depth >= depth_min) & (df.depth <= depth_max)]
    if df.empty:
        return placeholder(f"Profile: {common_name(variable)}",
                           f"No values between {depth_min:g} and {depth_max:g} m on the dive "
                           f"{dive_start:%b %d %H:%M}–{dive_end:%H:%M}.",
                           height=PROFILE_HEIGHT)

    df = df.sort_index().reset_index()
    common = dict(x=variable, y="depth", flip_yaxis=True,
                  xlabel=label(variable, data), ylabel="Depth (m)",
                  height=PROFILE_HEIGHT, responsive=True)
    line = df.hvplot.line(color=LINE_COLOR, line_width=1.5, **common)
    dots = df.hvplot.scatter(color=LINE_COLOR, size=8, hover_cols=["time"], **common)

    return (line * dots).opts(xaxis="top")


if __name__ == "__main__":
    from figures.preview import load_preview_data, show
    data = load_preview_data()
    dive_start, dive_end = data.latest_dive()
    show(make_profile(data, "sci_water_temp", dive_start, dive_end, 0, 400), "Profile")