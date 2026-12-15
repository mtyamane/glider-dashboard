"""Glider dashboard.

Compiles the controls and figures together on one page. The work happens in::

    cards/summary.py             deployment summary cards (next to the map)
    cards/status.py              current-status-data cards (next to the T-S diagram)
    figures/map.py               make_map()
    figures/vertical_profile.py  make_profile()
    figures/echogram.py          make_echogram()     when "Echogram" is selected
    figures/ts_diagram.py        make_ts_diagram()   last dive, next to the current-status-data cards
    figures/heatmap.py           make_heatmap()      one per selected "heatmap" variable
    figures/timeseries.py        make_timeseries()   one per selected "timeseries" variable
    controls/sliders.py          time and depth sliders
    controls/input_box.py        exact time and depth entry boxes
    controls/variables.py        the three pickers; defaults and exceptions (names, units, plot types)
    glider_data.py               loads the glider files

Each area of the page stays in place, and a change in the sidebar redraws only
the figures it affects (see "CONNECT CONTROLS TO FIGURES" below).

Example:
    From this folder, run the dashboard (``--dev`` reloads it on every save)::

        $ panel serve app.py --dev

    or preview one figure on its own (or ``.timeseries`` / ``.heatmap``)::

        $ python -m figures.map

Attributes:
    DATA_DIR (str): Folder with the sbd/, tbd/ and cache/ folders.
    DEPLOY_START (str): Deployment start; earlier data (dock tests) is
        ignored.
    RECOVERED (bool): True once the deployment is over: the cards then say
        "Recovered" and nothing is flagged as overdue.
    NOW (str or None): Time the cards measure ages from; None means the real
        clock. Set it to replay a moment, e.g. for a class demo.
    ACCENT (str): The dashboard's main colour: the top bar, card headers,
        and "primary" buttons all follow it, in light and dark mode.
    data (GliderData): The glider data, loaded once per server.
    FULL_START (pandas.Timestamp): Start of the whole deployment.
    FULL_END (pandas.Timestamp): End of the whole deployment.
    science_figures (dict): Science figures on the page, by variable.
    engineering_figures (dict): Engineering figures on the page, by variable.
    profile_figures (dict): Profile figures on the page, by variable.
    shown_profiles (dict): The dive and depth range the profiles show.
"""

import holoviews as hv
import panel as pn

from cards.status import status_cards
from cards.summary import summary_cards
from controls.input_box import make_depth_input_box, make_time_input_box
from controls.sliders import make_depth_slider, make_time_slider
from controls.variables import (
    ECHOGRAM,
    make_engineering_picker,
    make_profile_picker,
    make_science_picker,
    plot_type,
)
from figures.echogram import make_echogram
from figures.heatmap import make_heatmap
from figures.map import make_map
from figures.timeseries import make_timeseries
from figures.ts_diagram import make_ts_diagram
from figures.vertical_profile import make_profile
from glider_data import load_glider

pn.extension("echarts", sizing_mode="stretch_width")   # ECharts draws the battery gauges

"""LOAD DATA."""
DATA_DIR = "data"                  # folder with sbd/, tbd/, cache/, netcdf/
DEPLOY_START = "2025-04-17 18:00"  # ignore dock tests before this time
RECOVERED = True                   # True once the deployment is over; False while the glider is at sea
NOW = None                         # None = the real clock. For demos, e.g. NOW = "2025-05-09 01:00"


@pn.cache
def get_data():
    """Load the glider files once per server.

    ``@pn.cache`` keeps the result, so every browser tab shares one copy.

    Returns:
        GliderData: The data from ``DATA_DIR``, starting at ``DEPLOY_START``.
    """
    return load_glider(DATA_DIR, start=DEPLOY_START)

# Update: 12-13-26
# Figures aren't cached. The slow part is drawing it for the browser.
# Now we keep figures on the page and redraw only when a change affects them.
# Matplotlib plots still redraw every point, so these end up taking the most time. 

data = get_data()



"""CONTROLS."""
time_slider = make_time_slider(data)
depth_slider = make_depth_slider(data)
time_box = make_time_input_box(time_slider) 
depth_box = make_depth_input_box(depth_slider)
science_picker = make_science_picker(data)
engineering_picker = make_engineering_picker(data)
profile_picker = make_profile_picker(data)

FULL_START, FULL_END = time_slider.start, time_slider.end    # the whole deployment



"""DRAWING AREAS AND FUNCTIONS.

Each area is a Column that stays on the page, and each figure sits in its own
slot (a small Column) inside it. A change only redraws the figures it affects:

    pick / remove a variable   draw / remove just that figure
    time slider                time series zoom (no redraw); map and heatmaps redraw;
                               profiles redraw only if the latest dive changes
    depth slider               heatmaps and profiles redraw

Update: 12-13-26
The sliders are now read with .value_throttled instead of built with value_throttled.
"""
map_area = pn.Column()
science_area = pn.Column()
engineering_area = pn.Column()
profile_header = pn.pane.Markdown()
profile_grid = pn.GridBox(ncols=3)
profile_area = pn.Column(profile_header, profile_grid)
status_header = pn.pane.Markdown()
status_area = pn.Column()
ts_header = pn.pane.Markdown()
ts_area = pn.Column()

science_figures = {}
engineering_figures = {}
profile_figures = {}
shown_profiles = {"dive": None, "depth": None}   # which dive and depth range the profiles show

def zoom_with_time_slider(figure):
    """Let an hvPlot/HoloViews figure follow the time slider by changing its x range.

    The figure is drawn once for the whole deployment; moving the slider then only
    moves the x axis, so no data is sent to the browser again.

    Args:
        figure: A figure from a figure function: an hvPlot/HoloViews plot or
            a Panel pane such as a placeholder box.

    Returns:
        holoviews.DynamicMap or the original figure: The plot, linked to the
        time slider, or the figure unchanged if it isn't an hvPlot/HoloViews
        plot (e.g. placeholder text).
    """
    if isinstance(figure, (hv.Element, hv.Overlay)):
        return figure.apply.opts(xlim=time_slider.param.value_throttled, framewise=True)
    return figure

def draw_variable(variable):
    """Draw one Science or Engineering figure, using the variable's plot type.

    Heatmaps are drawn for the current time window and depth range. Time
    series are drawn for the whole deployment and then follow the time slider
    (see ``zoom_with_time_slider``).

    Args:
        variable (str): The variable's original name.

    Returns:
        A figure Panel can display, from ``make_heatmap`` or
        ``make_timeseries``.
    """
    if plot_type(variable, data) == "heatmap":
        start, end = time_slider.value_throttled
        depth_min, depth_max = depth_slider.value_throttled
        return make_heatmap(data, variable, start, end, depth_min, depth_max)
    return zoom_with_time_slider(make_timeseries(data, variable, FULL_START, FULL_END))

def show_chosen(area, figures, chosen):
    """Show one figure per chosen variable, in the order picked.

    Figures already on the page are reused; only newly picked variables are
    drawn, and figures for variables no longer picked are removed.

    Args:
        area (panel.Column): The area on the page to fill.
        figures (dict): The area's figures by variable (e.g.
            ``science_figures``). Updated in place.
        chosen (list of str): Original names of the picked variables.

    Returns:
        None: ``area`` and ``figures`` are updated in place.
    """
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
    """Redraw the heatmaps on the page for the current time window and depth range.

    Time series aren't redrawn: they follow the time slider by themselves.

    Returns:
        None: Each heatmap's slot on the page is updated in place.
    """
    for figures in (science_figures, engineering_figures):
        for variable, slot in figures.items():
            if plot_type(variable, data) == "heatmap":
                slot.objects = [draw_variable(variable)]

def redraw_map():
    """Redraw the map for the current time window.

    Returns:
        None: ``map_area`` is updated in place.
    """
    start, end = time_slider.value_throttled
    map_area.objects = [make_map(data, start, end)]

def draw_profile(variable, dive_start, dive_end, depth_min, depth_max):
    """Draw one vertical profile for a single dive.

    Args:
        variable (str): The variable's original name, or ``ECHOGRAM``.
        dive_start (pandas.Timestamp): Start of the dive.
        dive_end (pandas.Timestamp): End of the dive.
        depth_min (float): Shallowest depth to show, in meters.
        depth_max (float): Deepest depth to show, in meters.

    Returns:
        A figure Panel can display, from ``make_echogram`` or
        ``make_profile``.
    """
    if variable == ECHOGRAM:
        return make_echogram(data, dive_start, dive_end, depth_min, depth_max)
    return make_profile(data, variable, dive_start, dive_end, depth_min, depth_max)

def update_profiles():
    """Show one profile per chosen variable for the latest dive in the time window.

    Profiles are redrawn only when that dive or the depth range changes; otherwise
    only newly picked variables are drawn. Reads the profile picker and both
    sliders.

    Returns:
        None: ``profile_header``, ``profile_grid``, ``profile_figures`` and
        ``shown_profiles`` are updated in place.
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
    profile_header.object = (f"## Profiles (latest dive): `{dive_start:%b %d %H:%M}` to `{dive_end:%b %d %H:%M}` UTC")
    profile_grid.ncols = min(len(chosen), 3)
    profile_grid.objects = [profile_figures[variable] for variable in chosen]

def redraw_status():
    """Show the current status data, and the T-S diagram of the last dive, at the window's end.

    With the time slider's end at the end of the deployment (where it starts),
    the cards show the newest data, measured from ``NOW``, and say whether the
    glider is ``RECOVERED``. With the end moved earlier they replay that
    moment: only data up to the end is used, "now" is the end, and the glider
    is still at sea. The T-S diagram shows the last dive that finished by then.

    Returns:
        None: ``status_header``, ``status_area``, ``ts_header`` and
        ``ts_area`` are updated in place.
    """
    end = time_slider.value_throttled[1]
    if end >= FULL_END:
        status_header.object = "## Current Status"
        status_area.objects = [status_cards(data, now=NOW, recovered=RECOVERED, ncols=2)]
    else:
        status_header.object = f"## Current Status (as of `{end:%b %d %H:%M}` UTC)"
        status_area.objects = [status_cards(data.window(None, end), now=end, recovered=False, ncols=2)]

    dive = data.latest_dive(end)
    if dive is None:
        ts_header.object = "## T-S Diagram"
        ts_area.objects = [pn.pane.Markdown("*No complete dive before the end of the time window.*")]
        return
    dive_start, dive_end = dive
    ts_header.object = f"## T-S Diagram (latest dive)"
    ts_area.objects = [make_ts_diagram(data, dive_start, dive_end, 0, depth_slider.end)]   # all depths



"""CALLBACKS AND CONNECTIONS."""
def on_science_change(event):
    """Update the Science area when the Science picker changes.

    Args:
        event (param.parameterized.Event): The change; ``event.new`` is the
            list of picked variables.

    Returns:
        None
    """
    show_chosen(science_area, science_figures, event.new)

def on_engineering_change(event):
    """Update the Engineering area when the Engineering picker changes.

    Args:
        event (param.parameterized.Event): The change; ``event.new`` is the
            list of picked variables.

    Returns:
        None
    """
    show_chosen(engineering_area, engineering_figures, event.new)

def on_profile_change(event):
    """Update the profiles when the profile picker changes.

    Args:
        event (param.parameterized.Event): The change (unused: the picker is
            read directly).

    Returns:
        None
    """
    update_profiles()


def on_time_change(event):
    """Redraw what depends on the time window: the map, heatmaps and profiles.

    Time series aren't redrawn: they follow the time slider by themselves.

    Args:
        event (param.parameterized.Event): The change (unused: the slider is
            read directly).

    Returns:
        None
    """
    redraw_map()
    redraw_heatmaps()
    update_profiles()
    redraw_status()


def on_depth_change(event):
    """Redraw what depends on the depth range: the heatmaps and profiles.

    Args:
        event (param.parameterized.Event): The change (unused: the slider is
            read directly).

    Returns:
        None
    """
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
redraw_status()
summary_area = summary_cards(data, now=NOW, recovered=RECOVERED)   # whole deployment: drawn once



"""LAYOUT."""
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
ACCENT = "#107bba"   # the dashboard's main color

# Build dashboard using FastListTemplate
dashboard = pn.template.FastListTemplate(
    title="Underwater Glider Data Nexus - Spring 2025 Deployment",
    accent_base_color=ACCENT,
    header_background=ACCENT,
    sidebar=[sidebar_col],
    main=[
        pn.Row(
            pn.Column("## Map", map_area),
            pn.Column("## Deployment summary", summary_area),
        ),
        pn.Row(
            pn.Column(status_header, status_area),
            pn.Column(ts_header, ts_area, width=460, sizing_mode="fixed"),
        ),
        pn.Column(profile_area),
        pn.Row(
            pn.Column("## Science", science_area),
            pn.Column("## Engineering", engineering_area),
        ),
],
)
dashboard.servable()