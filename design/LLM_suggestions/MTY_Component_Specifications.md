# Component Specifications

Specs for the core dashboard components in `use_cases.md`. Each follows the team template. HEALTH and QUICK are combined into one spec.

## Contents

- [MAP: Deployment Map](#map-deployment-map)
- [CONTROLS: Selection & Filter Controls](#controls-selection--filter-controls)
- [HEATMAP: Environmental & Biological Heatmaps](#heatmap-environmental--biological-heatmap)
- [LIVE: Latest Observations Panel](#live-latest-observations-panel)
- [STATUS: Status Cards (Glider Health + Quick Conditions)](#status-status-cards-glider-health-quick-conditions)
- [TIMESERIES: Engineering Time Series](#timeseries-engineering-time-series)

---

## MAP: Deployment Map

**What is the user trying to accomplish**

-   See where the glider is now, where it has been, and where its data was collected
-   Use the map to pick a deployment or an area, and to see where things happened (features, technical errors, biomass)

**Actions the user takes and information the system must provide**

-   open the dashboard --> map shows the active glider's current position, track, and surfacing locations, with the time of the last position
-   click or tap a point on the track --> popup with time, location, and the values measured there (FUTURE)
-   click a past deployment's track --> that deployment is selected in CONTROLS (FUTURE)
-   draw an area --> the other components show only data from that area (FUTURE)
-   turn layers on or off --> biomass, technical error locations, context layers (from OVERLAY) (FUTURE)

**Functional needs that imply system responsibilities**

-   draw glider tracks, surfacing locations, and the current position
-   show the time stamp and age of the last known position
-   zoom, pan, and reset the view
-   let the user select a deployment by clicking its track, and pass it to CONTROLS (FUTURE)
-   let the user draw an area, and pass it to CONTROLS as the selected region (FUTURE)
-   host map layers, each with its own legend and on/off toggle (FUTURE)
-   highlight the part of the track that matches the selected time range (FUTURE?)
-   link the cursor with HEATMAP and TIMESERIES: hovering a time there marks the position on the map, and the reverse (FUTURE)

**Preferences or accessibility**

-   on-hover labels for track points and icons
-   colorblind-safe colors for tracks and layers
-   plain-language legend
-   large touch targets on phones and tablets
-   readable on a classroom projector and in sunlight
-   light, low-bandwidth basemap for slow connections

**Standard operations and edge/exception operations**

-   Open dashboard

    -   Map centers on the active glider
        -   Glider icon at current position, track behind it, last-update time shown
    -   Click a track point
        -   Popup with time, location, and measured values
    -   Click a past deployment's track
        -   That deployment is selected; map zooms to fit it
    -   Draw an area
        -   Area outlined, other components update to that area
        -   Clear area returns to the full deployment
    -   Turn a layer on or off
        -   Layer appears or disappears, legend updates
    -   No active deployment
        -   Most recent deployment shown, labeled "No active deployment"
    -   No new position for a long time
        -   Icon marked as "last known position" with its age
    -   Gap in GPS between surfacings
        -   Path between fixes drawn as a dashed, estimated line
    -   Several gliders deployed
        -   Each glider gets a distinct icon and a legend entry
    -   Slow connection
        -   Track loads first, basemap tiles load at low resolution

-   When the user opens the dashboard, the system should center the map on the active glider, show its current position, track, and surfacing locations, and show how long ago the last position was reported

-   When the user clicks a point on the track, the system should show a popup with the time, location, and values measured at that point

-   When the user draws an area, the system should pass it to CONTROLS so every other component shows only data from inside it

-   When there is no active deployment, the system should show the most recent deployment and label it as finished

-   When the glider has not reported a position for longer than the stale threshold, the system should mark the icon as the last known position and show its age

**Assumptions, uncertainties, or domain terms your team needs to clarify**

-   **glider tracks**: glider position and surfacing locations. GPS fixes only happen at the surface; positions underwater are estimated. Decide whether to draw estimated positions.
-   uncertainty: the "stale position" threshold (hours without a fix)
-   uncertainty: data sources for human activity and pollution layers (#28)
-   uncertainty: basemap provider, and whether it works on slow satellite connections
-   uncertainty: how to accommodate colorblind users in layer colors

---

## CONTROLS: Selection & Filter Controls

**What is the user trying to accomplish**

-   Choose which deployment, glider, place, time, depth, and measurements the dashboard shows, so every view shows the same selection

**Actions the user takes and information the system must provide**

-   select a deployment (current or past) or a glider --> all views switch to it; the active deployment is marked
-   drag the time slider or pick dates --> all views show only that time range
-   choose months, seasons, or years --> views show only those periods
-   set a depth range --> views show only those depths
-   filter by time of day or day vs. night --> views show only those observations (FUTURE)
-   choose measurements, grouped as science and engineering --> views show only those measurements 
-   reset --> back to the default selection

**Functional needs that imply system responsibilities**

-   keep one shared selection and send it to every component (MAP, HEATMAP, TIMESERIES, LIVE, STATUS)
-   own the dashboard's only time slider (two handles) plus a date picker; HEATMAP and TIMESERIES follow it
-   deployment list with the active deployment marked (FUTURE)
-   accept a deployment or area picked on MAP (FUTURE)
-   measurement picker grouped as science and engineering
-   depth range slider
-   day/night and time-of-day filter (FUTURE)
-   show active filters as removable chips (FUTURE)
-   reset button (FUTURE)
-   save the selection in the page URL so it can be shared or bookmarked (FUTURE)
-   grey out options that have no data (FUTURE)

**Preferences or accessibility**

-   sliders and pickers work with a keyboard
-   plain-language labels with units
-   on-hover help for each control
-   controls collapse into a panel on phones
-   large touch targets

**Standard operations and edge/exception operations**

-   Open webpage

    -   Default selection loads
        -   Active deployment, default time window, default measurements
    -   Change deployment
        -   All views update
        -   Time range resets to the full span of that deployment
    -   Drag the time slider
        -   Views update when the user lets go
    -   Choose measurements
        -   Only chosen measurements appear in HEATMAP and TIMESERIES
    -   Reset
        -   Back to the default selection
    -   Selection has no data
        -   Message: "No observations in this range," with a link to the nearest range that has data
    -   End date before start date
        -   Not allowed; the handles can't cross
    -   Very large selection
        -   Warn the user and show a downsampled version
    -   Deployment still running
        -   The end of the slider follows the newest data

-   When the user changes any control, the system should update every component to the new selection

-   When the user selects a different deployment, the system should reset the time range to that deployment's full span

-   When the selection contains no observations, the system should say so

-   When the user copies the page URL, the system should include the current selection so the link opens the same view

**Assumptions, uncertainties, or domain terms your team needs to clarify**

-   **deployment**: one glider's mission from launch to recovery
-   uncertainty: the default time window when the dashboard opens (last 24 hours? last 7 days? full deployment?)
-   uncertainty: whether every filter applies to every component, or whether some panels keep their own settings
-   uncertainty: how to define day and night (sunrise and sunset at the glider's position, or fixed hours) and seasons

---

## HEATMAP: Environmental & Biological Heatmaps

**What is the user trying to accomplish**

-   See how environmental and biological measurements change with depth over time or along the track, to spot layers, patches, and fronts

**Actions the user takes and information the system must provide**

-   choose a measurement --> heatmap of depth against time, colored by value, with a legend and units
-   hover over a cell --> value, depth, time, location, and quality flag (FUTURE)
-   add more measurements --> heatmaps stacked on one shared time axis
-   zoom or pan --> all stacked heatmaps move together
-   switch the x axis --> time or distance along the track (FUTURE)

**Functional needs that imply system responsibilities**

-   turn glider profiles into a depth × time grid
-   color scale with legend and units
-   stacked panels that share the x axis and zoom, following the CONTROLS time slider
-   linked cursor with MAP and TIMESERIES
-   show the quality flag for each value on hover; hide data flagged as bad, with a toggle to show it (FUTURE)
-   leave data gaps blank instead of filling them in (FUTURE)
-   automatic color range, with a fixed range option
-   switch the x axis between time and distance along the track (FUTURE)
-   add new profiles as they arrive during a live deployment (FUTURE)

**Preferences or accessibility**

-   colorblind-safe, even colormaps (for example viridis or cividis)
-   on-hover value readout
-   plain-language measurement names, with tooltips from EXPLAIN
-   readable on a classroom projector

**Standard operations and edge/exception operations**

-   Select a measurement

    -   Heatmap appears for the current selection
        -   Add a second measurement
            -   Second heatmap stacks below, same time axis
        -   Hover
            -   Value, depth, time, location, and quality flag
            -   Matching position marked on MAP
        -   Zoom or pan
            -   All stacked heatmaps follow
    -   No data for the measurement
        -   Message in the panel instead of an empty grid
    -   Profiles far apart
        -   No filling in beyond the maximum gap; the gap stays blank
    -   A few extreme values
        -   Color range set from percentiles so outliers don't wash out the plot
    -   Data flagged as bad
        -   Hidden by default, with a toggle to show it hatched
    -   Slow connection or very long deployment
        -   Downsampled grid first, then full resolution

-   When the user selects a measurement, the system should show a heatmap of depth against time for the current selection, with a legend and units

-   When the user hovers over the heatmap, the system should show the value, depth, time, location, and quality flag, and mark that position on the map

-   When there is a gap between profiles longer than the maximum gap, the system should leave it blank instead of filling it in

-   When new profiles arrive during a live deployment, the system should add them to the right side of the heatmap

**Assumptions, uncertainties, or domain terms your team needs to clarify**

-   **profile**: one dive or climb of the glider, measuring from the surface down to depth or back
-   uncertainty: gridding or interpolation method, and the maximum gap to fill
-   uncertainty: whether active acoustic echograms are a version of this component or their own
-   uncertainty: which quality flag scheme is used, and which flags count as bad
-   uncertainty: how to accommodate colorblind users

---

## LIVE: Latest Observations Panel

**What is the user trying to accomplish**

-   See the newest observations from the glider and how old they are

**Actions the user takes and information the system must provide**

-   open the dashboard --> panel shows the latest values (temperature, salinity, chlorophyll, zooplankton biomass, position) with the time stamp and age ("2 hours ago")
-   click a value --> HEATMAP or TIMESERIES jumps to that time
-   leave the page open --> panel updates when new data arrives (FUTURE)

**Functional needs that imply system responsibilities**

-   fetch the latest record for the selected glider
-   check for new data on a fixed interval and update without a page reload (FUTURE)
-   show the time stamp in local time and UTC
-   show an age that keeps counting ("updated 2 hours ago") (FUTURE)
-   show freshness as fresh or stale (FUTURE)
-   show which glider and deployment the values come from (FUTURE)

**Preferences or accessibility**

-   large text
-   freshness shown with text and an icon, not color alone
-   on-hover definitions for each measurement
-   readable in sunlight and on a phone

**Standard operations and edge/exception operations**

-   Open webpage

    -   Latest values with time stamp and age
        -   New data arrives
            -   Values and age update
        -   Click a value
            -   HEATMAP or TIMESERIES jumps to that time
    -   Data is stale
        -   Warning such as "Last update 14 hours ago"
    -   No active deployment
        -   Final values from the last deployment, labeled as such
    -   A sensor is off or missing
        -   "—" with a short reason
    -   Latest value is flagged as bad
        -   Value shown with a flag icon, explanation on hover

-   When the user opens the dashboard, the system should show the latest value of each measurement with its time stamp and age

-   When new data arrives, the system should update the values and reset the age without reloading the page

-   When the newest data is older than the stale threshold, the system should show a warning with the age of the data

-   When a measurement has no recent value, the system should show a dash and the reason instead of an old number

**Assumptions, uncertainties, or domain terms your team needs to clarify**

-   **latest data**: gliders send data in batches when they surface, so "latest" means the last surfacing, not a continuous stream
-   uncertainty: freshness thresholds for fresh and stale
-   uncertainty: which measurements appear in the panel
-   uncertainty: refresh interval
-   uncertainty: whether times display in the user's time zone, UTC, or both

---

## STATUS — Status Cards (Glider Health + Quick Conditions)

**What is the user trying to accomplish**

-   Get an answer to "is it OK?" in a few seconds
-   Operators: is the glider healthy enough to keep going?
-   Public users: is the water warm or clear enough for a surf, dive, or beach trip?

**Actions the user takes and information the system must provide**

-   open the dashboard --> status cards for the current view
    -   operator view: battery level, sensor status, errors, warning level
    -   public view: water temperature as one number and a color scale, clarity from chlorophyll, and a temperature profile for divers (FUTURE)
-   click a card --> details (battery history in TIMESERIES, temperature by depth in HEATMAP) (FUTURE)

**Functional needs that imply system responsibilities**

-   one card layout shared by both views (FUTURE)
-   battery card: current level, warning and danger thresholds, and a warning or danger state (FUTURE)
-   sensor card: each sensor as OK, warning, or failed (FUTURE)
-   error card: recent errors with times (FUTURE)
-   conditions card: one temperature number and color scale for a selected location (#23)
-   temperature profile (a few depth bands) for divers, shown as an optional expansion of the conditions card (#22)
-   clarity estimate from chlorophyll, in plain language (FUTURE)
-   time stamp and age on every card
-   switch between operator and public views (FUTURE)
-   thresholds that experienced operators can set (FUTURE)

**Preferences or accessibility**

-   status shown with an icon, text, and color, never color alone
-   plain language ("Cold," "Clear," "Low battery")
-   range hints for new operators (#10)
-   large text, readable in sunlight
-   desktop and phone

**Standard operations and edge/exception operations**

-   Open webpage

    -   Cards for the current view, each with its time stamp
        -   Switch view
            -   Operator or public cards appear
        -   Click a card
            -   Details open in TIMESERIES or HEATMAP
    -   Battery below warning threshold
        -   Battery card turns to warning, with the level and threshold shown
    -   Battery below danger threshold
        -   Card turns to danger and moves to the top
    -   Sensor fails
        -   Sensor card shows failed, and the error appears in the error card
    -   Data is stale
        -   Card greyed out, with the age shown

-   When the user opens the dashboard, the system should show status cards for the current view, each with its time stamp and age

-   When the battery falls below the warning or danger threshold, the system should change the battery card to that state and show the level and the threshold

-   When a sensor fails, the system should mark it as failed on the sensor card and add the error to the error card

-   When the user selects a beach with no recent glider data nearby, the system should say there is no recent data instead of showing a number

**Assumptions, uncertainties, or domain terms your team needs to clarify**

-   **technical data**: data about glider hardware (battery, pitch/roll, etc.)
-   uncertainty: battery warning and danger thresholds, and who can change them
-   uncertainty: list of error codes and what each means in plain language
-   uncertainty: clarity from chlorophyll is an estimate; agree on wording
-   uncertainty: whether the two views are tabs, separate pages, or chosen by user role

---

## TIMESERIES: Engineering Time Series

**What is the user trying to accomplish**

-   See how the glider's engineering values change over the deployment, to judge whether it can keep going and to explain gaps or odd values in the science data

**Actions the user takes and information the system must provide**

-   choose engineering values (battery, dive depth, pitch/roll, and others) --> line plots on a shared time axis
-   hover --> value and time, with the matching position marked on MAP
-   drag across a time range --> CONTROLS updates to that range
-   view battery --> warning and danger threshold lines (FUTURE)
-   view errors --> error events marked on the time axis (FUTURE)

**Functional needs that imply system responsibilities**

-   plot several engineering values as stacked panels on one time axis
-   follow the CONTROLS time slider and share zoom with HEATMAP
-   draw threshold lines or bands (FUTURE)
-   mark error events, with details on hover (FUTURE)
-   add new points during a live deployment
-   linked cursor with MAP and HEATMAP
-   send a dragged time range to CONTROLS

**Preferences or accessibility**

-   different line styles as well as colors
-   on-hover labels
-   plain names with units ("Battery (%)," "Dive depth (m)")
-   works on desktop and phone

**Standard operations and edge/exception operations**

-   Choose engineering values

    -   Line plots appear, one panel per value
        -   Hover
            -   Value and time, position marked on MAP
        -   Drag a time range
            -   CONTROLS and the other components update to that range
        -   Live deployment
            -   New points added after each surfacing
    -   Gap in telemetry
        -   Line breaks at the gap instead of joining across it
    -   Value outside the sensor's possible range
        -   Point flagged, explanation on hover
    -   Very long deployment
        -   Downsampled for display, full resolution when zoomed in
    -   Battery reported in different units across gliders
        -   Units shown on the axis; no silent conversion

-   When the user chooses engineering values, the system should plot each one as a line on a shared time axis

-   When the battery line crosses the warning or danger threshold, the system should show the threshold line and mark where it crossed

-   When there is a gap in the telemetry, the system should break the line at the gap

-   When the user drags across a time range, the system should send that range to CONTROLS so every component updates

**Assumptions, uncertainties, or domain terms your team needs to clarify**

-   **technical data**: data about glider hardware (battery, pitch/roll, etc.)
-   uncertainty: which engineering values each glider reports
-   uncertainty: whether battery is reported as voltage, percent, or amp-hours
-   uncertainty: whether to show an estimate of the days of battery left
-   uncertainty: whether dive depth here is the glider's depth or the sensor's depth
-   uncertainty: how to accommodate colorblind users in line colors

