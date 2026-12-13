"""
Glider dashboard: Wireframe
=================================

This file only puts the pieces together. The work happens in:

    figures/map.py          make_map()              <- TODO: build glider track between start and end
    figures/heatmap.py      make_heatmap()          <- TODO: build heatmap function
    figures/timeseries.py   make_timeseries()       <- TODO: build time-series function
    controls/sliders.py     time and depth sliders                      <- TODO: minor tweaks to the sliders
    controls/variables.py   the variable picker and its variable lists  <- TODO: all available variables
    controls/profiles.py    profile picker (or slider)                  <- TODO: add a profile picker (or a profile slider)
    glider_data.py          loads the glider files

Run from this folder:     panel serve app.py --dev
Preview one figure:       python -m figures.map     (or .timeseries / .heatmap)
"""
from matplotlib.pyplot import title

import panel as pn

from controls.sliders import make_depth_slider, make_time_slider
from controls.variables import (make_engineering_picker, make_profile_picker,
                                make_science_picker, plot_type)
from figures.heatmap import make_heatmap
from figures.map import make_map
from figures.timeseries import make_timeseries
from figures.ts_diagram import make_ts_diagram
from figures.vertical_profile import make_profile
from glider_data import load_glider
from controls.input_box import make_depth_input_box, make_time_input_box


pn.extension(sizing_mode="stretch_width")


"""
LOAD DATA
"""
DATA_DIR = "data"                  # folder with sbd/, tbd/ and cache/
DEPLOY_START = "2025-04-17 18:00"  # ignore dock tests before this time

@pn.cache
def get_data():
    return load_glider(DATA_DIR, start=DEPLOY_START)

@pn.cache(max_items=200)                      # forget the oldest once 200 are stored
def cached_heatmap(variable, start, end, depth_min, depth_max):
    return make_heatmap(data, variable, start, end, depth_min, depth_max)

@pn.cache(max_items=200)                      # forget the oldest once 200 are stored
def cached_timeseries(variable, start, end):
    return make_timeseries(data, variable, start, end)

@pn.cache(max_items=200)                      # forget the oldest once 200 are stored
def cached_map(start, end):
    return make_map(data, start, end)

@pn.cache(max_items=200)                      # forget the oldest once 200 are stored
def cached_ts_diagram(start, end, depth_min, depth_max):
    return make_ts_diagram(data, start, end, depth_min, depth_max)

@pn.cache(max_items=200)                      # forget the oldest once 200 are stored
def cached_profile(variable, dive_start, dive_end, depth_min, depth_max):
    return make_profile(data, variable, dive_start, dive_end, depth_min, depth_max)

data = get_data()


"""
CONTROLS
"""
time_slider = make_time_slider(data)
depth_slider = make_depth_slider(data)
time_box = make_time_input_box(time_slider) 
depth_box = make_depth_input_box(depth_slider)
science_picker = make_science_picker(data)
engineering_picker = make_engineering_picker(data)
profile_picker = make_profile_picker(data)


# value_throttled changes only when you let go of a slider
time_window = time_slider.param.value_throttled
depth_range = depth_slider.param.value_throttled


"""
CONNECT CONTROLS TO FIGURES

Panel re-runs each function below whenever a control it's bound to changes.
The time-series and heatmap areas build one figure per selected variable,
so picking a variable adds a figure and removing it takes the figure away.
"""
def map_area(time_window):
    start, end = time_window
    return cached_map(start, end)


def figure_for(variable, start, end, depth_min, depth_max):
    """The right figure for one variable: science defaults to heatmap, engineering to time series,
    unless controls/variables.py lists an exception."""
    if plot_type(variable, data) == "heatmap":
        return cached_heatmap(variable, start, end, depth_min, depth_max)
    return cached_timeseries(variable, start, end)


def variables_area(chosen, time_window, depth_range):
    """One figure per variable chosen in a picker (Science or Engineering), in the order picked."""
    start, end = time_window
    depth_min, depth_max = depth_range
    if not chosen:
        return pn.pane.Markdown("*Pick a variable in the sidebar.*")
    return pn.Column(*[figure_for(variable, start, end, depth_min, depth_max) for variable in chosen])

def ts_diagram_area(time_window, depth_range):
    start, end = time_window
    depth_min, depth_max = depth_range
    return cached_ts_diagram(start, end, depth_min, depth_max)

def profile_area(chosen, time_window, depth_range):
    """One profile per chosen variable, for the latest dive in the time window."""
    start, end = time_window
    depth_min, depth_max = depth_range
    dive = data.latest_dive(end)
    if dive is None or not chosen:
        return pn.pane.Markdown("*Pick a profile variable in the sidebar.*")
    dive_start, dive_end = dive
    figures = []
    for variable in chosen:
        figures.append(cached_profile(variable, dive_start, dive_end, depth_min, depth_max))
    return pn.Column(
        pn.pane.Markdown(f"**{dive_start:%b %d %H:%M}** to **{dive_end:%b %d %H:%M}** UTC"),
        pn.GridBox(*figures, ncols=min(len(figures), 3)),
    )


"""
LAYOUT
"""
# Based on code from https://examples.holoviz.org/gallery/glaciers/glaciers.html
description = pn.pane.Markdown("""
# Blinky (Unit 1151)

Owned and operated by the <a href="https://sites.google.com/alaska.edu/uaf-oceans-lab/gliders?authuser=0" target="_blank" rel="noopener noreferrer">UAF Oceans Lab</a>.

This dashboard visualizes science and engineering data from Blinky (a Slocum underwater glider) during
a Spring 2025 deployment in the northern Gulf of Alaska.

Adjust the sliders and add/remove variables to explore the data!""")

img_glider = pn.pane.PNG(
    './assets/blinky.png',
    link_url='https://sites.google.com/alaska.edu/uaf-oceans-lab/gliders?authuser=0',
    align='center',
    sizing_mode='scale_width'
)

sidebar_col = pn.Column(
    img_glider,
    description,
    time_slider,
    time_box,
    depth_slider,
    depth_box,
    profile_picker,
    science_picker,
    engineering_picker,
    sizing_mode="stretch_width",
)



# Build dashboard using FastListTemplate
dashboard = pn.template.FastListTemplate(
    title=f"Underwater Glider Data Nexus - Spring 2025 Deployment",
    sidebar=[sidebar_col],
    main=[
        pn.Row(
            pn.Column("## Map",
                      pn.bind(map_area, time_window)),
            pn.Column("## T-S Diagram",
                      pn.bind(ts_diagram_area, time_window, depth_range))
        ),
        pn.Column("## Profiles (latest dive)",
                  pn.bind(profile_area, profile_picker, time_window, depth_range)),
        pn.Row(
            pn.Column("## Science",
                    pn.bind(variables_area, science_picker, time_window, depth_range)),
            pn.Column("## Engineering",
                    pn.bind(variables_area, engineering_picker, time_window, depth_range)),
        ),
],
)
dashboard.servable()
