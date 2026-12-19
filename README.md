<h1 align="center">
<img src="src/glider_dashboard/assets/gander-logo-wName.png" width="600">

Glider App for Near-real-time Data Exploration and Reports
</h1>
<br>

 > An interactive [Panel](https://github.com/holoviz/panel/) dashboard that brings together engineering, environmental, and biological data from [Slocum underwater gliders](https://www.teledynemarine.com/brands/webb-research/slocum-glider).

[![Tests](https://github.com/mtyamane/glider-dashboard/actions/workflows/testsuite.yaml/badge.svg)](https://github.com/mtyamane/glider-dashboard/actions/workflows/testsuite.yaml)
[![Coverage](https://img.shields.io/endpoint?url=https://gist.githubusercontent.com/mtyamane/04a91fd929c8f194deaec65540d84d3a/raw/coverage.json)](https://github.com/mtyamane/glider-dashboard/actions)
[![ruff](https://github.com/mtyamane/glider-dashboard/actions/workflows/ruff.yaml/badge.svg)](https://github.com/mtyamane/glider-dashboard/actions/workflows/ruff.yaml)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Dark mode](https://img.shields.io/badge/dark%20mode-ready-5a0fc8.svg)](#theming)
[![Built with Panel](https://img.shields.io/badge/built%20with-Panel-107bba.svg)](https://panel.holoviz.org/)

### Every dive deserves a gander.

**GANDER** reads the near-real-time files a Slocum glider sends home (`.sbd` and `.tbd`) and puts the glider's track, health, and ocean measurements on one page. Choose a time window, a depth range, and the variables you want, and the figures update to match.

[Quick Start](#quick-start) | [Dashboard Components](#dashboard-components) | [Use your own deployment](#use-your-own-deployment) | [Development](#development) | [Contributing](#contributing) | [Design Docs](design/) | [Name and Logo](design/name-and-logo.md) 

![Dashboard](src/glider_dashboard/assets/dash-1.png)

An example set up for Blinky (Unit 1151), a glider owned and operated by the [UAF Oceans Lab](https://sites.google.com/alaska.edu/uaf-oceans-lab/gliders).

## Quick Start
 
You need [conda](https://conda-forge.org/download/), [Git](https://git-scm.com/install/), and glider data. The map's background tiles also need an internet connection.
 
### 1. Install
 
```sh
git clone https://github.com/mtyamane/glider-dashboard.git
cd glider-dashboard
conda env create -f environment.yaml
conda activate glidydash
```
 
### 2. Add the data
 
Glider data is not stored in this repository. Put your copy in `src/glider_dashboard/data/`:
 
```text
src/glider_dashboard/data/
├── sbd/       flight-computer files (.sbd)
├── tbd/       science-computer files (.tbd)
├── cache/     sensor-list cache files (.cac), needed to decode the xbd files
└── netcdf/    echogram files (*_echogram.nc), optional
```
 
### 3. Run
 
```sh
cd src/glider_dashboard
panel serve app.py --show
```
 
The dashboard opens in your browser. Run the command from `src/glider_dashboard`, because the app looks for `data/` and `assets/` in the current folder.
 
## Dashboard Components
 
![Dashboard](src/glider_dashboard/assets/dash-2.png)

| Section | What it shows |
| --- | --- |
| **Map** | GPS fixes and surfacing track on an ocean basemap, with the first and last fixes marked |
| **Deployment Summary** | Status, days at sea, distance, number of dives, and battery left |
| **Current Status** | Last contact, mission, last position, next waypoint, battery voltage, vacuum and leak check, and battery left |
| **T-S diagram** | Temperature against salinity for the latest dive, colored by depth |
| **Profiles** | Selected variables against depth for the latest dive, plus an optional echogram |
| **Science** | Selected science variables: depth–time heatmaps, or time series for the echosounder and camera values |
| **Engineering** | Time series of selected flight variables, such as battery voltage |
 
### Controls
 
- **Time:** drag the slider, or type exact start and end times (UTC) and select **Apply**.
- **Depth:** drag the slider, or type a minimum and maximum in meters and select **Apply**. This changes the heatmaps and profiles.
- **Profiles, Science, and Engineering:** add or remove variables. Temperature, salinity, oxygen, and battery voltage are selected at the start.
 
To see the glider's status at an earlier moment, move the end of the time slider back. The current status cards, T-S diagram, and profiles then use only data up to that time. The deployment summary always covers the whole deployment.
 
### Data processing
 
Keep these steps in mind when you interpret the figures:
 
- **Quality control:** science samples are kept only if temperature is between −2 and 20 °C, conductivity is between 2 and 5 S/m, and pressure is above 0. Oxygen is kept between 1 and 150% saturation.
- **Salinity and density:** both are calculated with TEOS-10 ([GSW](https://teos-10.github.io/GSW-Python/)). Density uses the deployment's mean position.
- **Depth:** values are interpolated from the glider's `m_depth`. Gaps longer than 2 minutes are left blank.
- **Dives:** a gap of more than 10 minutes between science samples starts a new dive.
 
## Use your own deployment
 
Replace the files in `data/`, then review these settings. Paths are relative to `src/glider_dashboard/`.
 
| Setting | File | Purpose |
| --- | --- | --- |
| `DEPLOY_START` | `app.py` and `figures/constants.py` | Ignores earlier data, such as dock tests. Change it in both files. |
| `RECOVERED` | `app.py` | `True` after recovery, `False` while the glider is at sea |
| `NOW` | `app.py` | `None` uses the real clock. Set a time to replay a moment. |
| `BATTERY_CAPACITY_AH` | `cards/generic.py` | Battery capacity, used to work out the charge left |
| `THRESHOLDS` | `cards/status.py` | Vacuum and leak limits. **NOTE: The defaults are examples, so set them for your glider.** |
| `LOST_COMMS_HOURS` | `cards/summary.py` | Hours without data before the status reads "Lost Comms" |
| `SCIENCE`, `ENGINEERING` | `controls/variables.py` | Variable names, units, plot types, and color maps |
 
The page title, description, and glider photo are near the bottom of `app.py`. Modify these sections for your glider and deployment.

The quality-control limits are in `_add_water_column()` in `glider_data.py`, and expects the CTD and the oxygen sensor variable `sci_rinkoii_do`. A glider without them needs changes to `glider_data.py`.
 
Data is loaded once, when the server starts. Restart the server to pick up new files.
 
## Development
 
### Project layout
 
```text
glider-dashboard/
├── src/glider_dashboard/
│   ├── app.py            page layout, and links between controls and figures
│   ├── glider_data.py    loads, cleans, and combines the glider files
│   ├── cards/            summary and status cards
│   ├── controls/         sliders, input boxes, and variable pickers
│   ├── data/             stores all glider files
│   └── figures/          one module per figure
├── tests/                pytest suite
├── design/               user stories, use cases, meeting notes, and technology review
├── environment.yaml      conda environment
└── pyproject.toml        package metadata, pytest and Ruff settings
```
 
### Work on a figure
 
Reload the dashboard each time you save:
 
```sh
cd src/glider_dashboard
panel serve app.py --dev --show
```
 
Or preview one figure by itself, using the same data:
 
```sh
python -m figures.map        # or heatmap, timeseries, ts_diagram, echogram
```
 
### Test and lint
 
From the top folder of the repository, install the package once, then run the checks:
 
```sh
pip install --no-deps -e .
pytest
ruff check .
```
 
The tests use small made-up datasets, so they don't need the glider files. GitHub Actions runs both checks on every push.
 
### Built with
 
[Panel](https://panel.holoviz.org/) for the app; [hvPlot](https://hvplot.holoviz.org/), [HoloViews](https://holoviews.org/), [Bokeh](https://bokeh.org/), and [Matplotlib](https://matplotlib.org/) for the figures; [dbdreader](https://github.com/smerckel/dbdreader) to read the Slocum files; and [xarray](https://xarray.dev/), [pandas](https://pandas.pydata.org/), and [GSW](https://teos-10.github.io/GSW-Python/) for the data. The [design docs](design/README.md) include the technology review behind choosing Panel.
 
## Contributing
 
1. Fork the repository, or create a branch if you have access: `git switch -c my-feature`
2. Read the [design constitution](design/constitution.md). It covers docstrings, import order, human review of documentation, and declaring LLM use.
3. Make your change, and add or update tests.
4. Run `pytest` and `ruff check .`
5. Open a pull request.
 
Report bugs and suggest features in [GitHub issues](https://github.com/mtyamane/glider-dashboard/issues).
 
## Contributors

Mark Yamane ([@mtyamane](https://github.com/mtyamane), mtyamane@uw.edu), University of Washington, SAFS

Shilong Zhu ([@zslPID](https://github.com/zslPID)), University of Washington, Mechanical Engineering

Zoey Lkhagvajav ([@ZoljargalZoey](https://github.com/ZoljargalZoey)), University of Washington, BIME

Danner Peter ([@dannerjsp](https://github.com/dannerjsp)), University of Washington, BIME
 
## AI Usage

This project used large language models (LLMs) during development. In keeping
with common open-source practice, we list each tool, its version, and what it
was used for. Every AI-assisted contribution was reviewed by a team member, and
the team takes full responsibility for all code and documentation in this
repository.

### Tools used

| Tool | Version | Used for |
|------|---------|----------|
| Claude | Opus 5.5 (medium) | README drafting, design support, wireframe, code and docstring assistance |
| ChatGPT | GPT-6 | Design support |
| Gemini | Nano Banana 3 | Initial logo designs |

### Project-wide

- **README:** Claude drafted this README from the repository's code and documentation, using guidance from repos discussed in [`design/constitution.md`](design/constitution.md).
- **Design:** ChatGPT and Claude assisted with parts of the design work. Specific details can be found in [`design/LLM_suggestions`](design/LLM_suggestions).
- **Logo:** Gemini generated the first versions of the logo.
- **Wireframe:** Claude built the initial wireframe with placeholders so team
  members could each build their own components asynchronously and the initial draft of Google-style docstrings in all directories aside from `tests/`.

### By contributor

| Contributor | Files | AI assistance |
|-------------|-------|---------------|
| Shilong | `controls/input_box.py` | Set up the `RangeInputBox` class and wrote Google-style docstrings |
| Zoey | `figures/map.py` | Built the map section and wrote Google-style docstrings |
| Danner | `figures/heatmap.py` | Plot code corrections, missing data handling, x-axis label formatting |
| | `tests/test_heatmap.py` | Sample data setup |
| Mark | `cards/*` | Built suites of cards based on use cases that were manually refined.* |
|  | `controls/variables.py` | Added initial variable dictionaries from available data |
|  | `figures/echogram.py` | Modified pre-existing echogram code built in Matplotlib to use `hvplot.quadmesh` and minor Panel-specific spacing adjustments |
|  | `figures/preview.py` | Built `preview.py` during wireframe creation |
|  | `figures/timeseries.py` | Added NaN insertion `break_at_gaps` for clean line breaks |
|  | `figures/vertical_profile.py` | Added padding so profiles have shared visible depth range |

*Note: Claude tried to build `cards/*` from scratch, even though Panel already has a built-in `pn.Card` component. It ended up being easier to manually write the generic function. This was a good reminder to check Panel's documentation for existing components before attempting to use or accepting AI-generated workarounds.

## License
 
Distributed under the MIT License. See [LICENSE](LICENSE) for details.

<div align="center">

![Glidy the Gander on a glider](src/glider_dashboard/assets/glidy-ridingGlider-md.png)

Glidy the Gander (on a Glider)

</div>