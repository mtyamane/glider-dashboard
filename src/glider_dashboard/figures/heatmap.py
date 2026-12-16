"""Time by depth heatmap of one water-column variable.

The dashboard calls make_heatmap() once per selected water-column variable,
so each call draws a single variable. The signature is fixed: app.py calls
make_heatmap() exactly as written, so don't rename it or change its arguments. 

Example:
    Preview on its own, from the dashboard folder::

    $ python -m figures.heatmap
"""


import matplotlib.dates as mdates
import panel as pn
from figures.placeholder import placeholder
from matplotlib.figure import Figure


def make_heatmap(data, variable, start, end, depth_min, depth_max):
    """Draws a time by depth heatmap of one water-column variable.

    Each measurement is one dot at its time and depth, colored by its value,
    with the surface at the top. If no data falls in the time or depth range,
    an error message is returned in place of the figure.

    Args:
        data (GliderData): Glider data from glider_data.load_glider. Only data.sci is used.
        variable (str): Data name of one water-column variable, e.g. "temperature"
        start (pandas.Timestamp): Start of the time window.
        end (pandas.Timestamp): End of the time window. 
        depth_min (float): Shallowest depth to show (m).
        depth_max (float): Deepest depth to show (m).

    Returns:
        panel.pane.Matplotlib: The heatmap, or a placeholder pane with an 
        error message if the time or depth range has no data.
    """
    # Selects time range data.
    da = data.window(start, end).sci[variable].dropna("time")
    if da.size == 0:
        return placeholder("Error: No Time Data\n", "Selected time range is invalid.\n", height=250)    # Error message for invalid time inputs.
    
    # Selects depth range data.
    da = da.where((da.depth >= depth_min) & (da.depth <= depth_max), drop=True)
    if da.size == 0:
        return placeholder("Error: No Depth Data\n", "Selected depth range is invalid.\n", height=250)  # Error message for invalid depth inputs.
    
    # Draws the plot.
    fig = Figure(figsize=(8, 3))
    ax = fig.add_subplot()
    
    # Draws one dot per measurement.
    points = ax.scatter(da.time, da.depth, c=da.values, s=2) 
    ax.invert_yaxis()                                               # puts the surface at the top.
    
    # Adds labels
    ax.set_ylabel("Depth (m)")                                      # y-axis label
    ax.set_xlabel("Time")                                           # x-axis label
    ax.set_title(variable)                                          # plot title
    
    # Old x-axis label approach
    #ax.tick_params(axis="x", rotation=30)                          # rotates x-axis label
    #for label in ax.get_xticklabels():
    #    label.set_horizontalalignment("right")
    #    label.set_rotation_mode("anchor")
    
    # Short, readable date labels on x-axis that adapt to time range
    locator = mdates.AutoDateLocator()                              # picks where the date ticks go
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator)) # shortens date labels

    fig.colorbar(points, ax=ax, label=da.attrs.get("units", ""))    # adds color scale
    
    # Returns chart to panel.
    return pn.pane.Matplotlib(fig, tight=True, margin=0, sizing_mode="scale_width")



if __name__ == "__main__":
    from figures.preview import preview
    preview(make_heatmap, "Heatmap", 
            variable="sci_water_temp",      # data name
            start=None, end=None,           # use the whole deployment
            depth_min=0, depth_max=400)     # show 0 to 400m

