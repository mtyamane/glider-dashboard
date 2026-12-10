from figures.heatmap import make_heatmap
from glider_dashboard.glider_data import load_glider, GliderData

import pandas as pd
import panel  as pn
import xarray as xr
import pytest


df = pd.DataFrame({
    "salinity": [34, 37, 40, 29, 31, 37, 25, 23, 33],
    "sci_water_temp": [1.7, 5.1, 8.0, 11.2, 10.8, 7.3, 5.6, 4.6, 2.1],
    "time": pd.to_datetime(["2025-01-05", "2025-02-20", "2025-04-07", "2025-05-23", "2025-07-08", "2025-08-24", "2025-10-09", "2025-11-24", "2026-01-09"]),
    "depth": [125, 327, 71, 377, 57, 140, 12, 379, 114]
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


# Simulates the Time & Depth range dashboard sliders 
test_cases = [
  # (time start, time end, depth min, depth max)
    ("2025-03-03", "2025-11-28",  57, 327),
    ("2025-01-17", "2025-05-25",  12, 379),
    ("2025-08-20", "2025-08-30", 125, 140),
    ("2025-02-26", "2025-04-10",  71, 114),
    ("2025-10-11", "2025-12-17",  52, 379),
    ("2025-02-18", "2025-11-03", 346, 379),
    ("2025-01-21", "2025-08-09",  44, 279),
    ("2025-01-20", "2025-02-21", 216, 330)]

def test_heatmap_pattern():
    """
    author:     Danner
    reviewer:   Zoey
    category:   pattern test
    ---------- Thinkin' space ---------
    Runs the one-shot test multiple times through a range of values. 
    """    
    
    # Loop through each test slider iterations in 'test_cases'
    for row in test_cases:
        start, end, depth_min, depth_max = row      # splits row into four named values
        start_date = pd.to_datetime(start)          # converts dates into DateTime
        end_date = pd.to_datetime(end)
        
        # Filters Date AND Depth range
        rows = df[(df["time"] >= start_date) & (df["time"] <= end_date) & (df["depth"] >= depth_min) & (df["depth"] <= depth_max)]

        # Builds the heatmap with the same settings as the dashboard.
        result = make_heatmap(test_data, test_variable, start_date, end_date, depth_min, depth_max)

        print(result.object.axes[0].get_xlabel())
        print(result.object.axes[0].get_ylabel())

        # Checks if the dot count equals the number of expected rows.
        assert len(result.object.axes[0].collections[0].get_offsets()) == len(rows)

        # Checks whether y-axis label reads as "Depth (m)"
        assert result.object.axes[0].get_ylabel() == "Depth (m)"

        # Checks whether x-axis label reads as "Time"
        assert result.object.axes[0].get_xlabel() == "Time"