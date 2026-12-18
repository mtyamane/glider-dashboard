"""Tests for input_box.

This file is the test for the time and depth input boxes in input_box.py.
"""
import pandas as pd
import pytest
import xarray as xr

from glider_dashboard.controls.input_box import *
from glider_dashboard.controls.sliders import *
from glider_dashboard.glider_data import GliderData

"""
Build testing dataset
"""

df = pd.DataFrame(
    {
        "time": pd.to_datetime(
            ["2025-01-05", "2026-01-06", "2026-01-07", "2026-01-08", "2026-01-09"]
        ).tolist(),
        "depth": [5, 50, 120, 250, 344],
    }
)

test_sci = xr.Dataset.from_dataframe(df.set_index("time")).set_coords("depth")
test_eng = xr.Dataset(
    coords={"time": test_sci.time}
)  # only the times, for the time slider

test_data = GliderData(eng=test_eng, sci=test_sci, glider="test")

test_start = pd.to_datetime("2026-01-06")
test_last = pd.to_datetime("2026-01-08")

test_depth_min = 0
test_depth_max = 320


def test_input_box_smoke():
    """Smoke test to make sure the time and depth input boxes can be built from the sliders.

    author: zslPID
    reviewer: mtyamane
    category: smoke test
    """
    time_slider = make_time_slider(test_data)
    depth_slider = make_depth_slider(test_data)
    make_time_input_box(time_slider)
    make_depth_input_box(depth_slider)


def test_input_box_depth_oneshot():
    """One shot test that Apply moves the depth slider to exactly test_depth_min and test_depth_max.

    author: zslPID
    reviewer: mtyamane
    category: one-shot test
    """
    depth_slider = make_depth_slider(test_data)
    depth_box = make_depth_input_box(depth_slider)
    depth_box.low_box.value = test_depth_min
    depth_box.high_box.value = test_depth_max
    depth_box.apply()
    assert depth_slider.value_throttled == (test_depth_min, test_depth_max)


def test_input_box_time_oneshot():
    """One shot test that Apply moves the time slider to exactly test_start and test_last.

    author: zslPID
    reviewer: mtyamane
    category: one-shot test
    """
    time_slider = make_time_slider(test_data)
    time_box = make_time_input_box(time_slider)
    time_box.low_box.value = test_start
    time_box.high_box.value = test_last
    time_box.apply()
    assert time_slider.value_throttled == (test_start, test_last)


def test_input_box_depth_pattern():
    """Pattern test: any min depth with a max 10 m deeper is valid, so it is returned unchanged.

    author: zslPID
    reviewer: mtyamane
    category: pattern test
    """
    for min_depth in range(0, 340, 10):
        max_depth = min_depth + 10
        assert check_depth_range(min_depth, max_depth) == (min_depth, max_depth)


def test_input_box_time_pattern():
    """Pattern test: any start time with an end 1 day later is valid, so it is returned unchanged.

    author: zslPID
    reviewer: mtyamane
    category: pattern test
    """
    for start_time in pd.date_range("2025-01-05", "2026-01-08"):
        end_time = start_time + pd.Timedelta(days=1)
        assert check_time_range(start_time, end_time) == (start_time, end_time)


def test_input_box_timerange_edge():
    """Edge test to make sure a ValueError is raised when the start time is after the end time.

    author: zslPID
    reviewer: mtyamane
    category: edge test
    """
    with pytest.raises(ValueError, match="Start time must be earlier than end time"):
        check_time_range(test_last, test_start)


def test_input_box_depthrange_edge():
    """Edge test to make sure a ValueError is raised when the min depth is deeper than the max depth.

    author: zslPID
    reviewer: mtyamane
    category: edge test
    """
    with pytest.raises(ValueError, match="Min depth must be shallower than max depth"):
        check_depth_range(test_depth_max, test_depth_min)
