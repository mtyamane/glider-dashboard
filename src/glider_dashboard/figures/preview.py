"""
Show one figure on its own in the browser, without the rest of the dashboard.

Used by the block at the bottom of each figure file, so you can run, for example:

    python -m figures.heatmap        (from the dashboard folder)
"""
import pandas as pd
import panel as pn

from glider_data import load_glider

DATA_DIR = "data"                     # keep these two the same as in app.py
DEPLOY_START = "2025-04-17 18:00"


def preview(make_figure, title, **arguments):
    """Load the data, call make_figure(data, **arguments) and open the result in a browser tab."""
    data = load_glider(DATA_DIR, start=DEPLOY_START)
    # start/end of None mean "the whole deployment", the same as the dashboard's default
    if arguments.get("start") is None:
        arguments["start"] = pd.Timestamp(data.eng.time.values[0])
    if arguments.get("end") is None:
        arguments["end"] = pd.Timestamp(data.eng.time.values[-1])
    figure = make_figure(data, **arguments)
    pn.Column(f"## Preview: {title}", figure).show(title=f"Preview: {title}")
