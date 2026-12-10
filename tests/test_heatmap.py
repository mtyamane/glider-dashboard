from figures.heatmap import make_heatmap
from glider_dashboard.glider_data import load_glider, GliderData

import pandas as pd
import panel  as pn
import xarray as xr
import pytest


df = pd.DataFrame({
    "salinity": [23,33,37,34,29,25,37,40,31],
    "sci_water_temp": [2,6,9,12,10,8,6,4,2],
    "time": pd.to_datetime(["2025-01-05", "2025-01-06", "2025-01-07", "2025-01-08", "2025-01-09", "2026-01-06", "2026-01-07", "2026-01-08", "2026-01-09"]),
    "depth": [12, 10, 13, 14, 15, 16, 11, 13, 15]
})

# Make the table into xarray
test_sci = xr.Dataset.from_dataframe(df.set_index("time")).set_coords("depth")

# Empty placeholder for engineering data
test_eng = xr.Dataset(coords={"time": test_sci.time})

# Wrap both in GliderData, like load_glider does
test_data = GliderData(eng=test_eng, sci=test_sci, glider='test')

test_variable = "salinity"                  # Column of test_sci to plot.
test_start = pd.to_datetime("2026-01-06")   # Time window.
test_last = pd.to_datetime("2026-01-09")
test_depth_min = 0                          # Depth range (m).
test_depth_max = 7000


def test_heatmap_smoke():
    """
    author:     Danner
    reviewer:   Zoey
    category:   smoke test
    ---------- Thinkin' space ---------
    Simple smoke test just to make sure that make_heatmap() actually runs.
    """
    
    make_heatmap(test_data, test_variable, test_start, test_last, test_depth_min, test_depth_max)
    return


def test_heatmap_oneshot():
    """
    author:     Danner
    reviewer:   Zoey
    category:   one-shot test
    ---------- Thinkin' space ---------
    Checking for a specific output from make_heatmap().
    Output is going to be the heatmap that we see on the dashboard. 
    But I need to make sure that the test sees that one is produced. 
    """
    # Stores plot in variable 'result'.
    result = make_heatmap(test_data, test_variable, test_start, test_last, test_depth_min, test_depth_max)
    
    # Checks if 'result' is a Matplotlib pane.
    assert isinstance(result, pn.pane.Matplotlib)


def test_heatmap_time_edge():
    """
    author:     Danner
    reviewer:   Zoey
    category:   edge test
    ---------- Thinkin' space ---------
    Testing what happens if the time range input is out of range, i.e. end is before start.
    Check that the make_heatmap() function resolves that.
    Should return the placeholder with a message naming the empty time range.
    """
    # Swapped the positions of test_start and test_last to see if it still runs. Update: it does, but plot is empty. 
    result = make_heatmap(test_data, test_variable, test_last, test_start, test_depth_min, test_depth_max)
    
    # Checks if 'result' is a Markdown
    assert isinstance(result, pn.pane.Markdown)
    
    # Checks if the error message contains the text "No Data"
    assert "No Time Data" in result.object


def test_heatmap_depth_edge():
    """
    author:     Danner
    reviewer:   Zoey
    category:   edge test
    ---------- Thinkin' space ---------
    Testing what happens if the depth range input is out of range, i.e. depth_max is smaller than the depth_min.
    Check that the make_heatmap() function resolves that.
    Should return the placeholder with a message naming the empty depth range.
    """
    # Swapped the positions of test_depth_min and test_depth_max to see if it still runs. Update: it does, but plot empty. 
    result = make_heatmap(test_data, test_variable, test_start, test_last, test_depth_max, test_depth_min)
    
    # Checks if 'result' is a Markdown
    assert isinstance(result, pn.pane.Markdown)
    
    # Checks if the error message contains the text "No Data"
    assert "No Depth Data" in result.object


def test_heatmap_pattern():
    """
    author:     Danner
    reviewer:   Zoey
    category:   pattern test
    ---------- Thinkin' space ---------
    Runs the one-shot test multiple times through a range of values. 
    """
    


    pass
