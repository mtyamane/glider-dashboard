"""
One file per figure, so different people can work on them at the same time:

    map.py         make_map(data, start, end)
    timeseries.py  make_timeseries(data, variable, start, end)
    heatmap.py     make_heatmap(data, variable, start, end, depth_min, depth_max)

Preview a single figure without the dashboard, from the dashboard folder:

    python -m figures.map
"""
