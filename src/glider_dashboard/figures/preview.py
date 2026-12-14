"""Show one figure on its own in the browser, without the rest of the dashboard.

The block at the bottom of each figure file uses this module, so a single
figure can be checked while it is being written.

It loads the data with the same ``DATA_DIR`` and ``DEPLOY_START`` as app.py,
both from ``figures/constants.py``.

Example:
    From the dashboard folder::

        $ python -m figures.heatmap
"""
import pandas as pd
import panel as pn

from figures.constants import DATA_DIR, DEPLOY_START
from glider_data import load_glider


def preview(make_figure, title, **arguments):
    """Load the data, draw one figure and open it in a browser tab.

    Calls ``make_figure(data, **arguments)`` with the same data the dashboard
    loads. A ``start`` or ``end`` that is None or missing is replaced with the
    first or last time in the deployment, matching the dashboard's default
    time window.

    Args:
        make_figure (Callable): A figure function such as ``make_heatmap``.
            Its first argument must be the glider data.
        title (str): Shown at the top of the preview and in the browser tab.
        **arguments: The figure function's other arguments, by name, e.g.
            ``variable="m_battery", start=None, end=None``.

    Returns:
        None: The figure opens in a new browser tab, served until the
        command is stopped with Ctrl+C.
    """
    data = load_glider(DATA_DIR, start=DEPLOY_START)
    # start/end of None mean "the whole deployment", the same as the dashboard's default
    if arguments.get("start") is None:
        arguments["start"] = pd.Timestamp(data.eng.time.values[0])
    if arguments.get("end") is None:
        arguments["end"] = pd.Timestamp(data.eng.time.values[-1])
    figure = make_figure(data, **arguments)
    pn.Column(f"## Preview: {title}", figure).show(title=f"Preview: {title}")
