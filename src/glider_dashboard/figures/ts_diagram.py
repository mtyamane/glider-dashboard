"""
T-S DIAGRAM FIGURE

Signature (fixed: app.py calls exactly this):
    make_ts_diagram(data, start, end, depth_min, depth_max)  ->  anything Panel can display

Preview on its own:   python figures/ts_diagram.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # find the dashboard modules when run directly

import panel as pn                             # noqa: E402, F401

from figures.placeholder import placeholder    # noqa: E402
from matplotlib.figure import Figure           # noqa: E402
import hvplot.pandas                           # noqa: E402

def valid_data(data, start, end, depth_min, depth_max):
    """Basic input quality control."""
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
    """Temperature against salinity for every CTD sample, coloured by depth."""
    qc = valid_data(data, start, end, depth_min, depth_max)
    if qc != '':
        return placeholder("T–S diagram", qc, height=460)
    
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
        height=460, responsive=True,
    )


if __name__ == "__main__":
    from figures.preview import preview
    preview(make_ts_diagram, "T–S diagram", start=None, end=None, depth_min=0, depth_max=400)