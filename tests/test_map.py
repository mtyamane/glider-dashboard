from glider_dashboard.figures.map import make_map, gps_fixes, to_web_mercator
from glider_dashboard.glider_data import load_glider, GliderData

import pandas as pd
import xarray as xr
import pytest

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
    author: ZoljargalZoey
    reviewer: dannerjsp
    category: smoke test
    """
    make_map(test_data, test_start, test_end)
    return
    
def test_map_oneshot():
    """
    author: ZoljargalZoey
    reviewer: dannerjsp
    category: smoke test
    """
    ''' test gps_fix '''

def test_map_edge():
    """
    author: ZoljargalZoey
    reviewer: dannerjsp
    category: smoke test
    """
    ''' test to_web_mercator'''

def test_map_pattern():
    """
    author: ZoljargalZoey
    reviewer: dannerjsp
    category: smoke test
    """
    ''' test make_map'''
    