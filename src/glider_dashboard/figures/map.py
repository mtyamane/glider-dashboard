"""
MAP FIGURE
==========

Signature (fixed: app.py calls exactly this, so don't rename it or change the arguments):

    make_map(data, start, end)  ->  anything Panel can display

    data    GliderData from glider_data.load_glider (use data.eng for positions)
    start   pandas.Timestamp, start of the time window
    end     pandas.Timestamp, end of the time window

Return a Matplotlib figure wrapped in pn.pane.Matplotlib(fig, tight=True), an
hvPlot/HoloViews plot, or any other Panel pane. Use matplotlib.figure.Figure(),
not plt.subplots(): pyplot keeps every figure in memory inside a running server.

Preview on its own, from the dashboard folder:   python -m figures.map
"""
import panel as pn  # noqa: F401

from figures.placeholder import placeholder


def make_map(data, start, end):
    """TODO: draw the glider track between start and end.

    Useful data:  eng = data.window(start, end).eng
                  gps = eng[["m_gps_lat", "m_gps_lon"]].to_dataframe().dropna()
                  eng.m_lat, eng.m_lon            -> dead-reckoned track
                  eng.m_water_vx, eng.m_water_vy  -> depth-averaged currents (m/s)
    Example:      from matplotlib.figure import Figure
                  fig = Figure(figsize=(6, 6)); ax = fig.add_subplot()
                  ax.plot(gps.m_gps_lon, gps.m_gps_lat, ".")
                  return pn.pane.Matplotlib(fig, tight=True)
    """
    n_fixes = int(data.window(start, end).eng.m_gps_lat.notnull().sum())
    return placeholder(
        "Map",
        f"{n_fixes} GPS fixes between {start:%b %d %H:%M} and {end:%b %d %H:%M}",
        height=480,
    )


if __name__ == "__main__":
    from figures.preview import preview
    preview(make_map, "Map", start=None, end=None)
