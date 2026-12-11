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

def valid_data(data, variable, start, end):
    """Basic input quality control."""
    # start time before end time
    results = ''
    if start > end:
        results+="Start datetime must be before end datetime.\n"

    # required variables are present
    temp_df = data.eng.to_dataframe().dropna()
    var = variable
    missing = var not in temp_df.columns
    if missing:
        results+=f"Missing key(s): {missing}\n"

    return results

def make_timeseries(data, variable, start, end):
    qc = valid_data(data, variable, start, end)
    if qc != '':
        return placeholder("Time series", qc, height=460)
    
    dat = data.window(start, end).eng[variable]
    df = dat.to_dataframe().dropna()

    if df.empty:
        return placeholder(
            f"Time series: {variable}",
            f"{df.size:,} values · units: {dat.attrs.get('units', '?')}",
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
    unit_str = f"{variable} ({dat.attrs.get('units', '?')})"
    return df.reset_index().hvplot.line(
        x="time", y=variable, c='#000000', size=2,
        xlabel="Time", ylabel=unit_str,
        title=f"{len(df):,} samples",
        hover_cols=["time", variable],  # shown when you hover over a point
        height=300, responsive=True,
    )
    


if __name__ == "__main__":
    from figures.preview import preview
    preview(make_timeseries, "Time series", variable="m_battery", start=None, end=None)
