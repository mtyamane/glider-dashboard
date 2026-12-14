"""Time-series figure: one variable plotted against time.

The dashboard calls ``make_timeseries`` once for each selected variable whose
plot type is "timeseries", so each call draws just one variable. Keep the
function's name and arguments as they are, because app.py calls it as::

    make_timeseries(data, variable, start, end)

A figure function can return anything Panel can display: an hvPlot/HoloViews
plot, a Matplotlib figure wrapped in ``pn.pane.Matplotlib(fig, tight=True)``,
or another Panel pane. For Matplotlib, build figures with
``matplotlib.figure.Figure()``, not ``plt.subplots()``: pyplot keeps every
figure in memory inside a running server.

Sizes, colors and ``GAP`` come from ``figures/constants.py``.

Example:
    Preview this figure on its own, from the dashboard folder::

        $ python -m figures.timeseries
"""
import hvplot.pandas  # noqa: F401  (adds .hvplot to DataFrames)
import numpy as np
import pandas as pd
import panel as pn  # noqa: F401
from controls.variables import label
from figures.constants import GAP, LINE_COLOR, LINE_WIDTH, SHORT_HEIGHT
from figures.placeholder import placeholder


def break_at_gaps(df, column, gap=GAP):
    """Insert a NaN row before each reading that follows a long gap.

    Plotting libraries stop a line at a NaN, so the line breaks across the
    gap instead of joining the readings on either side with a straight line.

    Args:
        df (pandas.DataFrame): Readings indexed by time, in time order.
        column (str): Name of the column to keep and plot.
        gap (pandas.Timedelta): Longest spacing between readings that is
            still joined by the line. Defaults to ``GAP``.

    Returns:
        pandas.DataFrame: ``df[[column]]`` plus a NaN row one second before
        each reading that follows a gap longer than ``gap``, sorted by time.
    """
    after_gap = df.index.to_series().diff() > gap
    nan_rows = pd.DataFrame({column: np.nan}, index=df.index[after_gap] - pd.Timedelta("1s"))
    nan_rows.index.name = df.index.name
    return pd.concat([df[[column]], nan_rows]).sort_index()

def valid_data(data, variable, start, end):
    """Check the inputs before drawing anything.

    Checks that the time window is in order and that the variable exists in
    the science or engineering data.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        variable (str): Data name of the variable to plot, e.g. "m_battery".
        start (pandas.Timestamp): Start of the time window.
        end (pandas.Timestamp): End of the time window.

    Returns:
        str: One line per problem found, or an empty string if the inputs
        are fine.
    """
    # start time before end time
    results = ''
    if start > end:
        results+="Start datetime must be before end datetime.\n"

    # the variable is in the data (science or engineering)
    if variable not in data.sci and variable not in data.eng:
        results+=f"Missing key: {variable}\n"

    return results

def make_timeseries(data, variable, start, end):
    """Plot one variable against time.

    The line breaks where readings are more than ``GAP`` apart (see
    ``break_at_gaps``). Invalid inputs, or a time window with no values,
    give a placeholder box with a message instead of a plot.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        variable (str): Data name of one variable, science or engineering,
            e.g. "m_battery".
        start (pandas.Timestamp): Start of the time window.
        end (pandas.Timestamp): End of the time window.

    Returns:
        holoviews.Curve or panel.pane.Markdown: An hvPlot line plot titled
        with the number of samples, or a placeholder box if there is
        nothing to plot.
    """
    qc = valid_data(data, variable, start, end)
    if qc != '':
        return placeholder("Time series", qc, height=SHORT_HEIGHT)
    
    dat = data.window(start, end).get(variable)
    # dropna only on the variable: depth is missing at the surface, where many readings are taken
    df = dat.to_dataframe().dropna(subset=[variable])

    if df.empty:
        return placeholder(
            f"Time series: {label(variable, data)}",
            "No values in the selected time window.",
            height=SHORT_HEIGHT,
            )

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
    n_samples = len(df)
    df = break_at_gaps(df, variable)
    return df.reset_index().hvplot.line(
        x="time", y=variable, color=LINE_COLOR, line_width=LINE_WIDTH,
        xlabel="Time", ylabel=label(variable, data),    # e.g. "Battery voltage (V)"
        title=f"{n_samples:,} samples",
        hover_cols=["time", variable],  # shown when you hover over a point
        height=SHORT_HEIGHT, responsive=True,
    )



if __name__ == "__main__":
    from figures.preview import preview
    preview(make_timeseries, "Time series", variable="m_battery", start=None, end=None)
