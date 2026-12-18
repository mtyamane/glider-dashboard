"""Map figure: where the glider surfaced, on an ocean basemap.

The dashboard calls ``make_map`` whenever the time slider changes, to show the
GPS fixes taken inside the time window. Keep the function's name and
arguments as they are, because app.py calls it as::

    make_map(data, start, end)

The map is built in three steps:

1. ``gps_fixes`` picks the GPS fixes (taken while the glider is at the
   surface) in the time window and drops missing or impossible positions.
2. ``to_web_mercator`` converts longitude and latitude (degrees) to Web
   Mercator meters, the coordinates that web map tiles use.
3. ``make_map`` draws the track and the fixes on top of the Esri Ocean
   basemap (land, water and bathymetry). The browser loads the tiles, so
   the map needs internet access.

Example:
    Preview this figure on its own, from the dashboard folder::

        $ python -m figures.map

Attributes:
    OCEAN_TILES_URL (str): Address of the Esri Ocean basemap tiles; the
        browser fills in ``{Z}``, ``{Y}`` and ``{X}`` for each tile.
    MAP_HEIGHT (int): Height of the map, and of its placeholder box, in
        pixels.
"""
import holoviews as hv
import holoviews.plotting.bokeh  # noqa: F401  (registers the Bokeh backend so .opts() works)
import numpy as np
import pandas as pd
import panel as pn
from figures.placeholder import placeholder
from holoviews.util.transform import lon_lat_to_easting_northing

OCEAN_TILES_URL = (
    "https://server.arcgisonline.com/ArcGIS/rest/services/"
    "Ocean/World_Ocean_Base/MapServer/tile/{Z}/{Y}/{X}"
)
MAP_HEIGHT = 480


def gps_fixes(data, start, end):
    """List the GPS fixes between start and end.

    Rows with a missing position, or a latitude or longitude outside the
    possible range, are dropped.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        start (pandas.Timestamp or None): Start of the time window; None
            means no limit.
        end (pandas.Timestamp or None): End of the time window; None means
            no limit.

    Returns:
        pandas.DataFrame: One row per fix, in time order, with columns
        "time", "lat" and "lon" (decimal degrees). Empty, with the same
        columns, if no fix is in the time window.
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
    """Convert longitude and latitude to Web Mercator coordinates.

    Args:
        lon (array-like): Longitudes, in decimal degrees.
        lat (array-like): Latitudes, in decimal degrees, the same length as
            ``lon``.

    Returns:
        tuple of numpy.ndarray: ``(x, y)`` in meters, the same length as the
        inputs.
    """
    return lon_lat_to_easting_northing(np.asarray(lon, dtype=float),
                                       np.asarray(lat, dtype=float))


def make_map(data, start, end):
    """Draw where the glider surfaced between start and end on an ocean basemap.

    The fixes are joined by a line in time order. The first fix is a green
    triangle and the last a red square, and hovering over a fix shows its
    time and position.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        start (pandas.Timestamp): Start of the time window.
        end (pandas.Timestamp): End of the time window.

    Returns:
        panel.pane.HoloViews or panel.pane.Markdown: The interactive map,
        titled with the number of fixes and the time window, or a
        placeholder box if the window has no GPS fixes.
    """
    fixes = gps_fixes(data, start, end)
    if fixes.empty:
        return placeholder("Map", "No GPS fixes in the selected time window.",
                           height=MAP_HEIGHT)

    fixes["x"], fixes["y"] = to_web_mercator(fixes.lon, fixes.lat)

    basemap = hv.Tiles(OCEAN_TILES_URL, name="Esri Ocean")
    track = hv.Path(fixes[["x", "y"]]).opts(color="black", line_width=1, alpha=0.6)
    surfacings = hv.Points(fixes, kdims=["x", "y"], vdims=["time", "lat", "lon"]).opts(
        color="navy", size=6,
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