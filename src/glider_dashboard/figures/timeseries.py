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
import hvplot.pandas  # noqa: F401  (adds .hvplot to DataFrames)
import numpy as np
import pandas as pd
import panel as pn  # noqa: F401

from controls.variables import label
from figures.placeholder import placeholder

# Break the line where readings are further apart than this, so outages show as a
# gap instead of a straight line. Kept longer than the normal time between dives 
# and surfacings (~3 h), so ordinary dives stay joined.
GAP = pd.Timedelta("1h")

def break_at_gaps(df, column, gap=GAP):
    """Insert a NaN row just before each reading that follows a gap longer than `gap`.

    Plotting libraries stop a line at a NaN, so the line breaks there.
    """
    after_gap = df.index.to_series().diff() > gap
    nan_rows = pd.DataFrame({column: np.nan}, index=df.index[after_gap] - pd.Timedelta("1s"))
    nan_rows.index.name = df.index.name
    return pd.concat([df[[column]], nan_rows]).sort_index()

def valid_data(data, variable, start, end):
    """Basic input quality control."""
    # start time before end time
    results = ''
    if start > end:
        results+="Start datetime must be before end datetime.\n"

    # the variable is in the data (science or engineering)
    if variable not in data.sci and variable not in data.eng:
        results+=f"Missing key: {variable}\n"

    return results

def make_timeseries(data, variable, start, end):
    qc = valid_data(data, variable, start, end)
    if qc != '':
        return placeholder("Time series", qc, height=460)
    
    dat = data.window(start, end).get(variable)
    # dropna only on the variable: depth is missing at the surface, where many readings are taken
    df = dat.to_dataframe().dropna(subset=[variable])

    if df.empty:
        return placeholder(
            f"Time series: {label(variable, data)}",
            "No values in the selected time window.",
            height=300,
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
        x="time", y=variable, color="black", line_width=1,
        xlabel="Time", ylabel=label(variable, data),    # e.g. "Battery voltage (V)"
        title=f"{n_samples:,} samples",
        hover_cols=["time", variable],  # shown when you hover over a point
        height=300, responsive=True,
    )



if __name__ == "__main__":
    from figures.preview import preview
    preview(make_timeseries, "Time series", variable="m_battery", start=None, end=None)
