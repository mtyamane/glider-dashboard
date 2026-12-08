"""
HEATMAP FIGURE
==============

Signature (fixed: app.py calls exactly this, so don't rename it or change the arguments):

    make_heatmap(data, variable, start, end, depth_min, depth_max)  ->  anything Panel can display

    data       GliderData from glider_data.load_glider (use data.sci)
    variable   data name of ONE water-column variable, e.g. "temperature"
    start      pandas.Timestamp, start of the time window
    end        pandas.Timestamp, end of the time window
    depth_min  float, shallowest depth to show (m)
    depth_max  float, deepest depth to show (m)

The dashboard calls this once per selected water-column variable, so draw just
one variable per call.

Return a Matplotlib figure wrapped in pn.pane.Matplotlib(fig, tight=True), an
hvPlot/HoloViews plot, or any other Panel pane. Use matplotlib.figure.Figure(),
not plt.subplots(): pyplot keeps every figure in memory inside a running server.

Preview on its own, from the dashboard folder:   python -m figures.heatmap
"""
import panel as pn                                       # noqa: F401  (you'll need it)
from matplotlib.figure import Figure

from figures.placeholder import placeholder


def make_heatmap(data, variable, start, end, depth_min, depth_max):
    """TODO: draw a time x depth heatmap of one water-column variable.

    Useful data:  da = data.window(start, end).sci[variable].dropna("time")
                  da = da.where((da.depth >= depth_min) & (da.depth <= depth_max), drop=True)
                  da.time, da.depth, da.values   -> one value per sample
    Start simple: a scatter of time vs depth coloured by the value
                  (ax.scatter(da.time, da.depth, c=da.values, s=2)).
    Then try binning into a grid: 3-hourly time bins and 1-2 m depth bins
    (xarray's groupby with BinGrouper / TimeResampler, or pandas pd.cut +
    groupby), then ax.pcolormesh.
    """
    da = data.window(start, end).sci[variable].dropna("time")
    da = da.where((da.depth >= depth_min) & (da.depth <= depth_max), drop=True)
    fig = Figure(figsize=(8, 3))
    ax = fig.add_subplot()
    points = ax.scatter(da.time, da.depth, c=da.values, s=2)    # draws one dot per measurement: time across, depth down, color showing the value.
    ax.invert_yaxis()                                           # puts the surface at the top.
    ax.set_ylabel("Depth (m)")                                  # add labels
    ax.set_title(variable)
    fig.colorbar(points, ax=ax, label=da.attrs.get("units", "")) # add colorscale
    return pn.pane.Matplotlib(fig, tight=True, margin=0, sizing_mode="scale_width") # returns chart to panel



if __name__ == "__main__":
    from figures.preview import preview
    preview(make_heatmap, "Heatmap", variable="sci_water_temp",
            start=None, end=None, depth_min=0, depth_max=400)
