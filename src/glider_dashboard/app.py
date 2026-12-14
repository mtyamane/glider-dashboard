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

import holoviews as hv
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

# Update: 12-13-26
# Figures aren't cached. The slow part is drawing it for the browser.
# Now we keep figures on the page and redraw only when a change affects them.
# Matplotlib plots still redraw every point, so these end up taking the most time. 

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

FULL_START, FULL_END = time_slider.start, time_slider.end    # the whole deployment

"""
CONNECT CONTROLS TO FIGURES

Each area is a Column that stays on the page, and each figure sits in its own
slot (a small Column) inside it. A change only redraws the figures it affects:

    pick / remove a variable   draw / remove just that figure
    time slider                time series zoom (no redraw); map and heatmaps redraw;
                               profiles redraw only if the latest dive changes
    depth slider               heatmaps and profiles redraw

Update: 12-13-26
The sliders are now read with .value_throttled instead of built with it.
"""
map_area = pn.Column()
science_area = pn.Column()
engineering_area = pn.Column()
profile_header = pn.pane.Markdown()
profile_grid = pn.GridBox(ncols=3)
profile_area = pn.Column(profile_header, profile_grid)

science_figures = {}
engineering_figures = {}
profile_figures = {}
shown_profiles = {"dive": None, "depth": None}   # which dive and depth range the profiles show

def zoom_with_time_slider(figure):
    """
    Let an hvPlot/HoloViews figure follow the time slider by changing its x range.

    The figure is drawn once for the whole deployment; moving the slider then only
    moves the x axis, so no data is sent to the browser again.
    """
    if isinstance(figure, (hv.Element, hv.Overlay)):
        return figure.apply.opts(xlim=time_slider.param.value_throttled, framewise=True)
    return figure


def draw_variable(variable):
    """One Science / Engineering figure, drawn with the variable's plot type."""
    if plot_type(variable, data) == "heatmap":
        start, end = time_slider.value_throttled
        depth_min, depth_max = depth_slider.value_throttled
        return make_heatmap(data, variable, start, end, depth_min, depth_max)
    return zoom_with_time_slider(make_timeseries(data, variable, FULL_START, FULL_END))


def show_chosen(area, figures, chosen):
    """Show one figure per chosen variable, in the order picked, reusing figures already shown."""
    for variable in list(figures):
        if variable not in chosen:
            del figures[variable]
    for variable in chosen:
        if variable not in figures:
            figures[variable] = pn.Column(draw_variable(variable))     # only new figures are drawn
    if chosen:
        area.objects = [figures[variable] for variable in chosen]
    else:
        area.objects = [pn.pane.Markdown("*Pick a variable in the sidebar.*")]


def redraw_heatmaps():
    """Redraw the heatmaps on screen (they depend on the time window and depth range)."""
    for figures in (science_figures, engineering_figures):
        for variable, slot in figures.items():
            if plot_type(variable, data) == "heatmap":
                slot.objects = [draw_variable(variable)]


def redraw_map():
    start, end = time_slider.value_throttled
    map_area.objects = [make_map(data, start, end)]


def draw_profile(variable, dive_start, dive_end, depth_min, depth_max):
    return make_profile(data, variable, dive_start, dive_end, depth_min, depth_max)


def update_profiles():
    """
    Show one profile per chosen variable for the latest dive in the time window.

    Profiles are redrawn only when that dive or the depth range changes; otherwise
    only newly picked variables are drawn.
    """
    chosen = profile_picker.value
    dive = data.latest_dive(time_slider.value_throttled[1])
    depth = depth_slider.value_throttled
    if dive is None or not chosen:
        profile_figures.clear()
        profile_header.object = "*Pick a profile variable in the sidebar.*"
        profile_grid.objects = []
        return
    if (dive, depth) != (shown_profiles["dive"], shown_profiles["depth"]):
        profile_figures.clear()                      # a different dive or depth range: redraw all
        shown_profiles["dive"], shown_profiles["depth"] = dive, depth
    for variable in list(profile_figures):
        if variable not in chosen:
            del profile_figures[variable]
    dive_start, dive_end = dive
    for variable in chosen:
        if variable not in profile_figures:
            profile_figures[variable] = draw_profile(variable, dive_start, dive_end, *depth)
    profile_header.object = (f"**{dive_start:%b %d %H:%M}** to **{dive_end:%H:%M}** UTC")
    profile_grid.ncols = min(len(chosen), 3)
    profile_grid.objects = [profile_figures[variable] for variable in chosen]


# callbacks for the pickers
def on_science_change(event):
    show_chosen(science_area, science_figures, event.new)


def on_engineering_change(event):
    show_chosen(engineering_area, engineering_figures, event.new)


def on_profile_change(event):
    update_profiles()


def on_time_change(event):
    redraw_map()
    redraw_heatmaps()
    update_profiles()


def on_depth_change(event):
    redraw_heatmaps()
    update_profiles()

# connect callbacks to the pickers
science_picker.param.watch(on_science_change, "value")
engineering_picker.param.watch(on_engineering_change, "value")
profile_picker.param.watch(on_profile_change, "value")
time_slider.param.watch(on_time_change, "value_throttled")
depth_slider.param.watch(on_depth_change, "value_throttled")

# draw everything once for the starting selections
redraw_map()
show_chosen(science_area, science_figures, science_picker.value)
show_chosen(engineering_area, engineering_figures, engineering_picker.value)
update_profiles()

start  = time_slider.value_start
end = time_slider.value_end
depth_min = depth_slider.value_start
depth_max = depth_slider.value_end
ts_area = make_ts_diagram(data, start, end, depth_min, depth_max)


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
            pn.Column("## Map", map_area),
            pn.Column("## T-S Diagram", ts_area)
        ),
        pn.Column("## Profiles (latest dive)", profile_area),
        pn.Row(
            pn.Column("### Science", science_area),
            pn.Column("### Engineering", engineering_area),
        ),
],
)
dashboard.servable()
