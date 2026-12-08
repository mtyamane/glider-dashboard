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

How this map is built
---------------------
1. gps_fixes()        picks the GPS fixes (glider at the surface) in the time window
                      and drops missing or impossible positions.
2. to_web_mercator()  converts longitude/latitude (degrees) to Web Mercator
                      metres, the coordinates that web map tiles use.
3. make_map()         draws the surfacing track and points on top of the
                      Esri Ocean basemap (land, water and bathymetry). The tiles
                      are loaded by the browser, so the map needs internet access.
"""
import holoviews as hv
import holoviews.plotting.bokeh  # noqa: F401  (registers the Bokeh backend so .opts() works)
import numpy as np
import pandas as pd
import panel as pn
from holoviews.util.transform import lon_lat_to_easting_northing

from figures.placeholder import placeholder

OCEAN_TILES_URL = (
    "https://server.arcgisonline.com/ArcGIS/rest/services/"
    "Ocean/World_Ocean_Base/MapServer/tile/{Z}/{Y}/{X}"
)
MAP_HEIGHT = 480


def gps_fixes(data, start, end):
    """Return the GPS fixes between start and end as a DataFrame.

    Parameters
    ----------
    data : GliderData
        Output of glider_data.load_glider.
    start, end : pandas.Timestamp or None
        Time window (None means no limit on that side).

    Returns
    -------
    pandas.DataFrame
        Columns "time", "lat", "lon" (decimal degrees), one row per fix,
        sorted by time. Rows with missing or out-of-range positions are dropped.
    """
    eng = data.window(start, end).eng
    fixes = pd.DataFrame({
        "time": pd.to_datetime(eng.time.values),
        "lat": eng.m_gps_lat.values,
        "lon": eng.m_gps_lon.values,
    }).dropna()
    valid = fixes.lat.between(-90, 90) & fixes.lon.between(-180, 180)
    return fixes[valid].sort_values("time").reset_index(drop=True)


def to_web_mercator(lon, lat):
    """Convert longitude/latitude in degrees to Web Mercator x/y in metres.

    Parameters
    ----------
    lon, lat : array-like
        Longitudes and latitudes in decimal degrees, same length.

    Returns
    -------
    tuple of numpy.ndarray
        (x, y) in metres, same length as the inputs.
    """
    return lon_lat_to_easting_northing(np.asarray(lon, dtype=float),
                                       np.asarray(lat, dtype=float))


def make_map(data, start, end):
    """Draw where the glider surfaced between start and end on an ocean basemap.

    Parameters
    ----------
    data : GliderData
        Output of glider_data.load_glider.
    start, end : pandas.Timestamp
        Time window from the dashboard's time slider.

    Returns
    -------
    panel.pane.HoloViews or panel.pane.Markdown
        The interactive map, or a placeholder message when the window has no
        GPS fixes.
    """
    fixes = gps_fixes(data, start, end)
    if fixes.empty:
        return placeholder("Map", "No GPS fixes in the selected time window.",
                           height=MAP_HEIGHT)

    fixes["x"], fixes["y"] = to_web_mercator(fixes.lon, fixes.lat)
    fixes["day"] = (fixes.time - fixes.time.iloc[0]) / pd.Timedelta("1D")   # colour scale

    basemap = hv.Tiles(OCEAN_TILES_URL, name="Esri Ocean")
    track = hv.Path(fixes[["x", "y"]]).opts(color="black", line_width=1, alpha=0.6)
    surfacings = hv.Points(fixes, kdims=["x", "y"], vdims=["day", "time", "lat", "lon"]).opts(
        color="day", cmap="viridis", size=6, colorbar=True,
        clabel="days since first fix in window",
        tools=["hover"], hover_tooltips=[("time", "@time{%F %H:%M}"),
                                         ("lat", "@lat{0.0000}"),
                                         ("lon", "@lon{0.0000}")],
        hover_formatters={"@time": "datetime"},
    )
    first = hv.Points(fixes.iloc[[0]], kdims=["x", "y"], label="first fix").opts(
        color="limegreen", marker="triangle", size=14, line_color="black")
    last = hv.Points(fixes.iloc[[-1]], kdims=["x", "y"], label="last fix").opts(
        color="red", marker="square", size=12, line_color="black")

    overlay = (basemap * track * surfacings * first * last).opts(
        xaxis=None, yaxis=None, legend_position="top_left",
        title=f"{len(fixes)} GPS fixes, {start:%b %d %H:%M} to {end:%b %d %H:%M}",
    )
    return pn.pane.HoloViews(overlay, height=MAP_HEIGHT, sizing_mode="stretch_width")


if __name__ == "__main__":
    from figures.preview import preview
    preview(make_map, "Map", start=None, end=None)
