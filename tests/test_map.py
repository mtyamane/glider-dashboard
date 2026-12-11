""" 
- This file contains tests for the map.py module in the figures package. 
The tests are designed to verify the functionality of the make_map and gps_fixes functions, 
ensuring they handle various scenarios correctly.
- Our team built a small fake GliderData with 5 GPS fixes (Jan 5-9, 2025) so the tests 
don't need the complicated real glider data. All 4 members used similar fake data but 
slightly different according to the function being tested.
"""

from figures.map import make_map, gps_fixes
from glider_data import GliderData

import pandas as pd
import xarray as xr
import pytest
import numpy as np
import panel as pn

df = pd.DataFrame ({
    "m_gps_lat": [31, 29, 20, 32, 33],
    "m_gps_lon": [10, 12, 16, 14, 20], 
    "time": pd.to_datetime(["2025-01-05", "2025-01-06", "2025-01-07", "2025-01-08", "2025-01-09"]).tolist(),
    "depth": [12, 10, 13, 14, 15],
})

test_eng = xr.Dataset.from_dataframe(df.set_index("time")).set_coords("depth")
test_sci = xr.Dataset(coords={"time": test_eng.time})
test_data = GliderData(eng=test_eng, sci=test_sci, glider='test')

test_start = pd.to_datetime("2025-01-06")
test_end = pd.to_datetime("2025-01-08")

def test_map_smoke():
    """
    Author: ZoljargalZoey
    Reviewer: dannerjsp
    Category: Smoke test
    Simple smoke test to check that make_map runs without errors on the fake data 
    within the time window of Jan 6-8, 2025.
    """

    make_map(test_data, test_start, test_end)
    return
    
def test_map_oneshot():
    """
    Author: ZoljargalZoey
    Reviewer: dannerjsp
    Category: One shot test
    One shot test checking that gps_fixes returns exactly expected rows, in time order, 
    with the columns "time", "lat" and "lon".
    """
    # First, I identified which fixes fall between January 6th and January 8th, 2025
    # (both ends included): lat = [29, 20, 32], lon = [12, 16, 14].
    # Running the function on the fake data
    actual = gps_fixes(test_data, test_start, test_end)
    
    # print(actual) #Commented out when not needed to see the output values.

    assert actual.lat.tolist() == [29, 20, 32]
    assert actual.lon.tolist() == [12, 16, 14]
    assert actual.time.astype(str).tolist() == ["2025-01-06", "2025-01-07", "2025-01-08"]
    assert list(actual.columns) == ["time", "lat", "lon"]

def test_map_edge_gps_fixes_bad_positions():
    """
    Author: ZoljargalZoey
    Reviewer: dannerjsp
    Category: Edge test
    Edge test checking that gps_fixes drops rows with missing or impossible position
    (latitude outside -90, 90; longitude outside -180, 180)
    """

    bad_df = pd.DataFrame ({ 

        "m_gps_lat": [31, np.nan, 200, 32, -95, 30, 34],
        "m_gps_lon": [10, 12, 16, -190, 20, 200, np.nan],
        "time": pd.to_datetime(["2025-01-05", "2025-01-06", "2025-01-07", "2025-01-08", "2025-01-09", "2025-01-10", "2025-01-11"]),
    })

    bad_eng = xr.Dataset.from_dataframe(bad_df.set_index("time"))
    bad_sci = xr.Dataset(coords={"time": bad_eng.time})
    bad_data = GliderData(eng=bad_eng, sci=bad_sci, glider="test")

    result = gps_fixes(bad_data, None, None)

    assert len(result) == 1
    assert result.lat.tolist() == [31]
    assert result.lon.tolist() == [10]
    return

def test_map_edge_gps_fixes_empty_window():
    """
    Author: ZoljargalZoey
    Reviewer: dannerjsp
    Category: Edge test
    Edge test checking if gps_fixes returns an empty DataFrame with the columns "time", "lat, and "lon",
    not an error, when no fixes fall within the time window.
    """

    result = gps_fixes(test_data,
                       pd.to_datetime("2030-01-01"),
                       pd.to_datetime("2030-01-02"))
    
    assert len(result) == 0
    assert list(result.columns) == ["time", "lat", "lon"]
    return


def test_map_pattern():
    """
    Author: ZoljargalZoey
    Reviewer: dannerjsp
    Category: Pattern test
    Pattern test checking if make_map returns a map for every day that has a GPS fix, 
    and the "No GPS fixes" placeholder for every day that doesn't have a GPS fix.
    """

    days_with_fixes = ["2025-01-05", "2025-01-06", "2025-01-07", "2025-01-08", "2025-01-09"]
    days_without_fixes = ["2025-01-01", "2025-01-02", "2025-01-03", "2025-01-04", 
                        "2025-01-10", "2025-01-11", "2025-01-12", "2025-01-13", "2025-01-14"]

    # Days for which a map is expected.
    # Same day is used as both start and end to test how the function works for each day 
    # (i.e returning map for days with GPS fixes and returning "No GPS fixes" placeholder 
    # for days without GPS fixes.)
    for day in days_with_fixes:
        result = make_map(test_data, pd.to_datetime(day), pd.to_datetime(day))
        assert isinstance(result, pn.pane.HoloViews)

    # Days for which a placeholder is expected.
    for day in days_without_fixes:
        result = make_map(test_data, pd.to_datetime(day), pd.to_datetime(day))
        assert isinstance(result, pn.pane.Markdown)
    
    return





   
    