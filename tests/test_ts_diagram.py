from glider_dashboard.figures.ts_diagram import make_ts_diagram
from glider_dashboard.glider_data import load_glider, GliderData

import pandas as pd
import xarray as xr
import pytest

"""
data = load_glider(DATA_DIR, start=DEPLOY_START)
sci = data.window(start, end).sci
df = sci[["salinity", "sci_water_temp"]].to_dataframe().dropna()
df = df[(df.depth >= depth_min) & (df.depth <= depth_max)]

df = pd.DataFrame({
    "m_gps_lat": [31, 29, 20, 32, 33],
    "m_gps_lon": [10, 12, 16, 14, 20],
    "time": pd.to_datetime(["2025-01-05", "2026-01-06", "2026-01-07","2026-01-08", "2026-01-09"]).tolist(),
    "depth": [12, 10, 13, 14, 15],
})

test_eng = xr.Dataset.from_dataframe(df.set_index("time")).set_coords("depth")
test_sci = xr.Dataset(coords={"time": test_eng.time})  # empty, not needed for map
test_data = GliderData(eng=test_eng, sci=test_sci, glider='test')

test_start = pd.to_datetime("2026-01-06")
test_last = pd.to_datetime("2026-01-08")
"""


df = pd.DataFrame({
    "salinity": [31, 29, 20, 32, 33],
    "sci_water_temp": [10, 12, 16, 14, 20],
    "time": pd.to_datetime(["2025-01-05", "2026-01-06", "2026-01-07","2026-01-08", "2026-01-09"]).tolist(),
    "depth": [12, 10, 13, 14, 15],
})

test_sci = xr.Dataset.from_dataframe(df.set_index("time")).set_coords("depth")
test_eng = xr.Dataset(coords={"time": test_sci.time})  # empty, not needed for ts-diagram

test_data = GliderData(eng=test_eng, sci=test_sci, glider='test')

test_start = pd.to_datetime("2026-01-06")
test_last = pd.to_datetime("2026-01-08")

test_depth_min = 0
test_depth_max = 320

def test_ts_diagram_runs():
    """
    author: mtyamane
    reviewer: zslPID
    category: smoke test
    """
    make_ts_diagram(test_data, test_start, test_last, test_depth_min, test_depth_max)
    return

def test_ts_diagram_oneshot():
    """
    author: mtyamane
    reviewer: zslPID
    category: one-shot test
    """
    pass

def test_ts_diagram_pattern():
    """
    author: mtyamane
    reviewer: zslPID
    category: pattern test
    justification: some well thought out justification
    """
    pass

def test_ts_diagram_edge():
    """
    author: mtyamane
    reviewer: zslPID
    category: edge test
    """
    pass  # See how it's different from the original that I had?

