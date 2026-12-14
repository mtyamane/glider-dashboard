"""T-S diagram figure.

Temperature against salinity, colored by depth. Keep the function's name and
arguments as they are, because app.py calls it as::

    make_ts_diagram(data, start, end, depth_min, depth_max)

Sizes and colors come from ``figures/constants.py``.

Example:
    Preview this figure on its own::

        $ python -m figures.ts_diagram.py
"""

import hvplot.pandas  # noqa: F401
import panel as pn  # noqa: F401
from figures.placeholder import placeholder


def valid_data(data, start, end, depth_min, depth_max):
    """Check the inputs before drawing anything.

    Checks that the time window and depth range are in order and that the
    science data has ``salinity`` and ``sci_water_temp``.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        start (pandas.Timestamp): Start of the time window.
        end (pandas.Timestamp): End of the time window.
        depth_min (float): Shallowest depth to include, in meters.
        depth_max (float): Deepest depth to include, in meters.

    Returns:
        str: One line per problem found, or an empty string if the inputs
        are fine.
    """
    # start time before end time
    results = ''
    if start > end:
        results+="Start datetime must be before end datetime.\n"

    # required variables are present
    temp_df = data.sci.to_dataframe().dropna()
    vars = ['salinity', 'sci_water_temp']
    missing = [k for k in vars if k not in temp_df.columns]
    if missing:
        results+=f"Missing key(s): {missing}\n"

    # first depth shallower than last depth
    if depth_min > depth_max:
        results+="Start depth must be shallower than end depth.\n"

    return results

def make_ts_diagram(data, start, end, depth_min, depth_max):
    """Plot temperature against salinity for each CTD sample, colored by depth.

    Only samples inside the time window and depth range are used. Invalid
    inputs, or no CTD samples in range, give a placeholder box with a message
    instead of a plot.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        start (pandas.Timestamp): Start of the time window.
        end (pandas.Timestamp): End of the time window.
        depth_min (float): Shallowest depth to include, in meters.
        depth_max (float): Deepest depth to include, in meters.

    Returns:
        holoviews.Scatter or panel.pane.Markdown: An hvPlot scatter plot
        titled with the number of samples, or a placeholder box if there is
        nothing to plot.
    """
    qc = valid_data(data, start, end, depth_min, depth_max)
    if qc != '':
        return placeholder("T–S diagram", qc, height=480)
    
    sci = data.window(start, end).sci
    df = sci[["salinity", "sci_water_temp"]].to_dataframe().dropna()
    df = df[(df.depth >= depth_min) & (df.depth <= depth_max)]

    if df.empty:
        return placeholder("T–S diagram", "No CTD samples in this time window and depth range.", height=460)

    """ Matplotlib example
    fig = Figure(figsize=(6, 5))
    ax = fig.add_subplot()

    scat = ax.scatter(df.salinity, df.sci_water_temp, s=1, c=df.depth, cmap="viridis_r")
    cbar = fig.colorbar(scat, ax=ax)
    cbar.ax.invert_yaxis()
    cbar.set_label("Depth (m)", rotation=270, labelpad=15)

    ax.set_xlabel('Salinity (PSU)')
    ax.set_ylabel('Temperature (°C)')
    ax.set_title(f'{len(df):,} samples')
    return pn.pane.Matplotlib(fig, tight=True, height=460) """
    return df.reset_index().hvplot.scatter(
        x="salinity", y="sci_water_temp", c="depth", cmap="viridis_r", size=3,
        xlabel="Salinity (PSU)", ylabel="Temperature (°C)", clabel="Depth (m)",
        title=f"{len(df):,} samples",
        hover_cols=["time", "depth"],  # shown when you hover over a point
        height=480, responsive=True,
    ).opts(colorbar_opts={"background_fill_alpha": 0})   # no white box behind the colorbar


if __name__ == "__main__":
    from figures.preview import preview
    preview(make_ts_diagram, "T–S diagram", start=None, end=None, depth_min=0, depth_max=400)