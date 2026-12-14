"""Tests for ts_diagram.

This file holds helper functions and tests for the functions in `ts_diagram.py`
"""
import holoviews as hv
import numpy as np
import pandas as pd
import panel as pn
import xarray as xr

from glider_dashboard.figures.ts_diagram import make_ts_diagram
from glider_dashboard.glider_data import GliderData

"""Helper functions."""
def build_data(df):
    """Create a GliderData object from a pandas DataFrame.

    Helper function specific to tests that only require science variables from
    GliderData. Derives an empty engineering dataset from science.

    Args:
        df (pandas.DataFrame): Pandas DataFrame object. Requires at least one
            science variable with corresponding depth and time values.

    Returns:
        GliderData: ``df`` converted to a GliderData object.
    """
    test_sci = xr.Dataset.from_dataframe(df.set_index("time")).set_coords("depth")
    test_eng = xr.Dataset(coords={"time": test_sci.time})  # empty, not needed for ts-diagram
    return GliderData(eng=test_eng, sci=test_sci, glider='test')

def checks_ts_diagram(result, reference_df):
    """Use a reference pandas.DataFrame to check that the T-S diagram plotted correctly.

    Performs a one-shot test on the output (or, ``result``) of ``ts_diagram.make_ts_diagram``. 

    Args:
        result (holoviews.Scatter or panel.pane.Markdown): The output from ``ts_diagram.make_ts_diagram``
        reference_df (pandas.DataFrame or ): pandas.DataFrame with data ``result`` is supposed to contain.
            If reference_df is empty, ``result`` should be a placeholder with an error message.
    """
    if reference_df.empty:
        # if no data in range
        assert isinstance(result, pn.pane.Markdown)
        assert "No CTD samples in this time window and depth range." in result.object

    # check that scatterplot is built
    assert isinstance(result, hv.Scatter)

    # check that data used in scatterplot is correct (equivalent to reference df)
    pd.testing.assert_frame_equal(result.data, reference_df, rtol=1e-5, atol=1e-8, check_like=True) # checks data used in plot

    # check the correct columns in the df are used (k: x-axis, v: y-axis and color)
    assert [d.name for d in result.kdims] == ['salinity']
    assert 'sci_water_temp' in [d.name for d in result.vdims]
    assert 'depth' in [d.name for d in result.vdims]  # color gets added to vdims; plot is colored by depth

    # check axis labels
    opts = hv.Store.lookup_options("bokeh", result, "plot").kwargs
    assert opts["xlabel"] == "Salinity (PSU)"
    assert opts["ylabel"] == "Temperature (°C)"



"""Build testing dataset and parameters."""
test_df = pd.DataFrame({
    "salinity": [31., 29., 20., 32., 33.],
    "sci_water_temp": [10., 12., 16., 14., 20.],
    "time": pd.to_datetime(["2025-01-05", "2025-01-06", "2025-01-07","2025-01-08", "2025-01-09"]).tolist(),
    "depth": [10., 1., 13., 3., 15.],
})

test_data = build_data(test_df)

# time subset
test_start = pd.to_datetime("2025-01-05")
test_last = pd.to_datetime("2025-01-09")

# full depth range (past available depth range)
test_depth_min = 0
test_depth_max = 15



"""Tests."""
def test_ts_diagram_smoke():
    """Smoke test to see if ts_diagram runs with valid parameters.
    
    author: mtyamane
    reviewer: zslPID
    category: smoke test.
    """
    make_ts_diagram(test_data, test_start, test_last, test_depth_min, test_depth_max)

def test_ts_diagram_oneshot():
    """One-shot test to see if ts_diagram plots correctly.

    author: mtyamane
    reviewer: zslPID
    category: one-shot test.
    """
    result = make_ts_diagram(test_data, test_start, test_last, test_depth_min, test_depth_max)
    reference = test_df.copy()

    # verify plot is correct by testing data
    checks_ts_diagram(result, reference)

def test_ts_diagram_pattern():
    """Check ts_diagram works over a range of dates and depths.

    author: mtyamane
    reviewer: zslPID
    category: pattern test.
    """
    test_dates = pd.date_range(start="2025-01-05", end="2025-01-09", freq='12h') # every 6 hrs in full range
    test_depths = np.linspace(0., 15., 10)

    # keep last date and last depth constant (as if only the left sliders are moving)

    for first_date in test_dates:
        # filter dates
        date_filtered = test_df[
            (test_df["time"] >= first_date) & (test_df["time"] <= test_last)
        ]
        for first_depth in test_depths:
            # use function and get plot
            result = make_ts_diagram(test_data, first_date, test_last, first_depth, test_depth_max)

            # filter depths
            date_depth_filtered =  date_filtered[
                (date_filtered["depth"] >= first_depth) & (date_filtered["depth"] <= test_depth_max)
            ].reset_index(drop=True)

            # compare plot to reference data
            checks_ts_diagram(result, date_depth_filtered)


def test_ts_diagram_edge():
    """Tests that ts_diagram checks for valid parameters.

    author: mtyamane
    reviewer: zslPID
    category: edge test.
    """
    # check if ts_diagram returns placeholder when no data's available
    test_nodata_start = test_data.last_time + pd.Timedelta(days=1)
    test_nodata_last = test_nodata_start + pd.Timedelta(days=1)
    result = make_ts_diagram(test_data, test_nodata_start, test_nodata_last, test_depth_min, test_depth_max)
    assert isinstance(result, pn.pane.Markdown)
    assert "No CTD samples in this time window and depth range." in result.object

    # check if ts_diagram returns placeholder when date range is invalid
    result = make_ts_diagram(test_data, test_last, test_start, test_depth_min, test_depth_max)
    assert isinstance(result, pn.pane.Markdown)
    assert "Start datetime must be before end datetime." in result.object

    # check if ts_diagram returns placeholder when depth range is invalid
    result = make_ts_diagram(test_data, test_start, test_last, test_depth_max, test_depth_min)
    assert isinstance(result, pn.pane.Markdown)
    assert "Start depth must be shallower than end depth." in result.object
