"""
TIME-SERIES FIGURE
==================

Signature (fixed: app.py calls exactly this, so don't rename it or change the arguments):

    make_timeseries(data, variable, start, end)  ->  anything Panel can display

    data      GliderData from glider_data.load_glider (use data.eng)
    variable  data name of ONE engineering variable, e.g. "m_battery"
    start     pandas.Timestamp, start of the time window
    end       pandas.Timestamp, end of the time window

The dashboard calls this once per selected engineering variable, so draw just
one variable per call.

Return a Matplotlib figure wrapped in pn.pane.Matplotlib(fig, tight=True), an
hvPlot/HoloViews plot, or any other Panel pane. Use matplotlib.figure.Figure(),
not plt.subplots(): pyplot keeps every figure in memory inside a running server.

Preview on its own, from the dashboard folder:   python -m figures.timeseries
"""
import panel as pn  # noqa: F401

from figures.placeholder import placeholder


def make_timeseries(data, variable, start, end):
    """TODO: plot one engineering variable against time.

    Useful data:  series = data.window(start, end).eng[variable].dropna("time")
                  series.to_series()      -> a pandas Series indexed by time
                  series.attrs["units"]   -> units, e.g. "volts"
    """
    series = data.window(start, end).eng[variable].dropna("time")
    return placeholder(
        f"Time series: {variable}",
        f"{series.size:,} values · units: {series.attrs.get('units', '?')}",
        height=240,
    )


if __name__ == "__main__":
    from figures.preview import preview
    preview(make_timeseries, "Time series", variable="m_battery", start=None, end=None)
