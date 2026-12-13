# Use Cases

Built from the "What do our users need from our tool?" consensus workshop board, LLM suggestions, and the stories in `user_stories.md`. Each use case is one blue header column on the board. The purple summary notes from the board appear under **Board summary** in each use case. A story can belong to more than one use case.

**For pulling components:** each use case ends with a **Candidate Components** table. The tables share one set of component IDs (for example `MAP`, `HEALTH`). The **Component Catalog** at the end lists every component and the use cases that need it.

**Display conventions:**
* **Environmental data** (temperature, salinity, chlorophyll, and similar) and **biological data** (zooplankton biomass, acoustics) → **heatmap** (`HEATMAP`): depth against time or distance along the track, colored by value.
* **Engineering data** (battery, sensor status, dive depth, and other glider operational values) → **time series** (`TIMESERIES`).


## Summary

| # | Use Case | Board summary (purple notes) | Users |
|---|---|---|---|
| 1 | A Centralized Platform to View Past & Current Deployment Data | Live observations of glider (time stamp); Visualizing all three types of data together; Monitor glider battery level | Zooey (3), Hank (9), Sally (10), George (11), John (12), Mark (14), Allen (18), Jake (23), Joe (26), Dakota (31) |
| 2 | Analyze Zooplankton Biomass Over Space & Time with Environmental Context | Zooplankton activity over periods of time; Zooplankton in a given space; Temperature over time | Tam (1), Sammy (2), Nico (4), Namor (5), Marcus (8), Dr. Rivera (15), Josh (16), Tim (17), Marcus (24), Sue (25), Nora (28), Dakota (31) |
| 3 | User Friendly / Accessible (Not Just for Scientists or Glider Operators) | Recreational and educational purposes | Tam (1), Sammy (2), Nico (4), Namor (5), Carter (6), Marcus (8), Sally (10), Jack (13), Josh (16), Linda (20), Emma (22), Jake (23), Marcus (24), Sue (25), Paul (30), Elmo (32) |
| 4 | Summarize Biological & Technical Data from Each Deployment | Provide deployment summaries to assess economic value; Glider summaries with citations for observations (logs) | Carter (6), David (21), Derrick (27), Esme (29) |
| 5 | Securely Pull or Download Data | Viewing/pulling past deployment data; Access or download data | Zooey (3), Dr. Ellis (7), John (12), Jack (13), Mark (14), Dr. Rivera (15), Tim (17), Nora (28), Dakota (31) |
| 6 | Assist with Sampling Decisions | Data for glider deployment plan (telling the glider where to go) | Dr. Ellis (7), George (11), John (12), Sarah (19) |


---

# Use Case 1: A Centralized Platform to View Past & Current Deployment Data

### Who is the User?
* **Persona/Role:** Zooey (3), Ocean Conservationist/Drag Queen; Hank (9), Glider Operator; Sally (10), Glider Operator; George (11), Principal Investigator; John (12), Principal Investigator (Active Acoustics); Mark (14), Software Developer; Allen (18), Glider Pilot; Jake (23), Surfer; Joe (26), Technician; Dakota (31), Graduate Student
* **Context:** Operators, technicians, scientists, developers, and data users who want one place to see what a glider is doing now and what it did on past deployments, with biological, environmental, and operational data side by side.

### What Do They Want to Do with the Tool?
* **Board summary:**
  * Live observations of the glider, with a time stamp
  * Visualizing all three types of data together (biological, environmental, operational)
  * Monitor glider battery level
* **Primary Tasks:**
  * See the latest observations and when they were taken
  * Switch between current and past deployments in one place
  * View biological, environmental, and operational data on one shared timeline and map
  * Check battery level, sensor status, and errors
  * Add new data products to the same platform
* **Operational Workflows:**
  1. Open the platform on desktop (office) or mobile (field) (#9, #10, #26).
  2. Select a current or past deployment (#12, #31).
  3. Check the glider's latest position, the latest observations, and the time stamp of each (#3, #23).
  4. View environmental and biological data as heatmaps and engineering data as time series, aligned on the same time axis next to the map (#11, #31).
  5. Check the current battery level, battery over the deployment, sensor status, and errors. Respond to warning indicators (#9, #10, #18, #26).
  6. Check the quality of active acoustic data for the current deployment (#12).
  7. Leave the page open while it refreshes automatically (#18).
  8. Developers add new data modules, such as optical data from the plankton camera, that appear next to existing views (#14).

### What Needs and Desires Do They Have?
* One platform for both current and past deployments
* Latest observations with a visible time stamp
* Environmental and biological heatmaps and engineering time series on a shared time axis, next to the map
* Current battery level and battery history, sensor status, and an error list
* Hints for reasonable ranges, or warning/danger indicators, for new operators (#10)
* Display only (no glider control), with automatic refresh (#18)
* Desktop and mobile access
* A modular structure, so new data products can be added without breaking other views (#14)

### What Is Their Skill Level?
* Wide range: experienced hardware and operations staff with limited data skills (Hank, Allen, Joe), a first-deployment operator (Sally), domain scientists (George, John), programmers (Zooey, Dakota, Mark), and a surfer who wants one quick number (Jake).

### Candidate Components
| ID | Component | Why this use case needs it | Stories |
|---|---|---|---|
| `MAP` | Deployment Map | Shows the glider's track and current position for any deployment | 11, 31 |
| `LIVE` | Latest Observations Panel | Shows the newest values with time stamp and age | 3, 23 |
| `HEATMAP` | Environmental & Biological Heatmap | Shows environmental and biological data by depth and time | 11, 31 |
| `TIMESERIES` | Engineering Time Series | Plots battery and other engineering data over the deployment | 9, 18, 26, 31 |
| `CONTROLS` | Selection & Filter Controls | Picks the current or a past deployment | 12, 31 |
| `HEALTH` | Glider Health Panel | Shows battery now and over time, sensor status, errors, and warnings | 9, 10, 18, 26 |
| `QUICK` | Quick Conditions Card | Gives one number or profile for the latest coastal temperature | 23 |
| `RESPONSIVE` | Responsive & Lightweight Layout | Works on desktop and mobile | 9, 10, 26 |
| `API` | Data API | Feeds recent observations into outside apps | 3, 31 |
| `DOCS` | Data Dictionary & Documentation | Explains the data and how to add modules | 3, 14 |
| `MODULE` | Module Framework | Lets developers add views without breaking others | 14 |

**Original user stories:** #3, #9, #10, #11, #12, #14, #18, #23, #26, #31


---

# Use Case 2: Analyze Zooplankton Biomass Over Space & Time with Environmental Context

### Who is the User?
* **Persona/Role:** Tam (1), PNW Tribal Member; Sammy (2), Sea Witch; Nico (4), Surfer; Namor (5), K'uk'ulkan; Marcus (8), Commercial Fisherman; Dr. Rivera (15), ER MD & Public Health Specialist; Josh (16), Fisherman; Tim (17), Oceanographer; Marcus (24), Whale Watching Fan; Sue (25), Travel Instructor; Nora (28), Researcher; Dakota (31), Graduate Student
* **Context:** Users who want to know where zooplankton (and phytoplankton) are, how levels change across days, seasons, years, and cycles, and what temperature and other conditions were doing at the same time.

### What Do They Want to Do with the Tool?
* **Board summary:**
  * Zooplankton activity over periods of time
  * Zooplankton in a given space
  * Temperature over time
* **Primary Tasks:**
  * Compare zooplankton levels for the same months across years (#1)
  * Test whether zooplankton activity follows the lunar cycle, separating day from night (#2)
  * Compare years by El Niño / La Niña phase (#4)
  * Track phytoplankton and zooplankton trends across a territory and flag out-of-range readings (#5)
  * Find plankton-rich, warm, or cold water and biomass hotspots (#8, #16, #24, #25)
  * Look back at conditions for a specific date range and area (#15)
  * Study how temperature changes over time (#17)
  * Compare polluted locations with human activity (#28)
  * Relate environmental conditions to where plankton and fish gather (#31)
* **Operational Workflows:**
  1. Select a region (or draw an area) and a time window: date range, months, seasons, or a set of years (#1, #4, #5, #15).
  2. Choose the biological variable (zooplankton biomass, phytoplankton/chlorophyll) and the environmental context (temperature, salinity, others) (#15, #17, #31).
  3. See where it is: color-coded biomass layers and hotspots on the map (#8, #16, #24, #25).
  4. See how it changes: heatmaps of biomass and temperature by depth and time for the selection (#2, #17).
  5. Choose a comparison: across years, by climate phase, or across lunar cycles. Overlay moon phase and filter day vs. night (#1, #2, #4).
  6. Review readings flagged outside the normal range, such as blooms, crashes, temperature anomalies, and runoff signals (#5, #15).
  7. Add context layers such as human activity or pollution (#28).

### What Needs and Desires Do They Have?
* A map and a heatmap for the same selection
* Filters for region, date, season, year, depth, and day/night
* Multi-year, climate-phase, and lunar-cycle comparisons
* Environmental variables overlaid on biological data
* Flags for readings outside the normal range
* Color-coded biomass layers on the map
* Visible data source and observation age
* Plain-language legends for non-technical users
* Full-resolution temperature data for researchers (#17)

### What Is Their Skill Level?
* Mostly non-technical users working only through the interface (Tam, Sammy, Nico, Namor, Marcus, Josh, Marcus, Sue, Dr. Rivera). Some are technical (Tim, Dakota, Nora).

### Candidate Components
| ID | Component | Why this use case needs it | Stories |
|---|---|---|---|
| `MAP` | Deployment Map | Base map for selecting an area and seeing spatial patterns | 1, 5, 15, 28 |
| `LIVE` | Latest Observations Panel | Shows the latest observations with date and age | 8 |
| `HEATMAP` | Environmental & Biological Heatmap | Shows biomass and temperature by depth over time | 2, 5, 8, 16, 17, 24, 25 |
| `CONTROLS` | Selection & Filter Controls | Region, drawn area, date, season, depth, day/night | 1, 2, 15, 31 |
| `OVERLAY` | Context Layers | Moon phase, climate phase, human activity, pollution | 1, 2, 4, 28 |
| `ANOMALY` | Normal-Range Flags | Marks blooms, crashes, and temperature or runoff anomalies | 5, 15 |
| `EXPLAIN` | Plain-Language Layer | Plain legends and notes on what a pattern means | 1, 2, 4, 5 |

**Original user stories:** #1, #2, #4, #5, #8, #15, #16, #17, #24, #25, #28, #31


---

# Use Case 3: User Friendly / Accessible (Not Just for Scientists or Glider Operators)

### Who is the User?
* **Persona/Role:** Tam (1), PNW Tribal Member; Sammy (2), Sea Witch; Nico (4), Surfer; Namor (5), K'uk'ulkan; Carter (6), Policy Analyst; Marcus (8), Commercial Fisherman; Sally (10), Glider Operator; Jack (13), Curious Undergrad; Josh (16), Fisherman; Linda (20), High School Science Teacher; Emma (22), Diver; Jake (23), Surfer; Marcus (24), Whale Watching Fan; Sue (25), Travel Instructor; Paul (30), High School Student; Elmo (32), Parent
* **Context:** The public, recreational ocean users, teachers, students, and non-specialist professionals who need answers without scientific or programming training. They are often on a phone, in sunlight, on a slow connection, or using a classroom projector.

### What Do They Want to Do with the Tool?
* **Board summary:**
  * Recreational and educational purposes (Paul/Sue/Elmo, Emma, and Linda)
* **Primary Tasks:**
  * Get a quick answer on water temperature, clarity, or cleanliness in a few seconds (#22, #23, #32)
  * See where plankton layers are, color-coded on a map (#24, #25)
  * Learn what a glider does and what it measures (#20, #30)
  * Explore the ocean with kids (#32)
  * Understand any chart through plain-language labels (#1, #2, #4, #5, #6)
  * Find the dashboard through a search engine (#25)
  * Use the dashboard on slow connections and in sunlight (#8, #16)
* **Operational Workflows:**
  1. Find the dashboard through a search engine and open it on a phone, tablet, laptop, or projector (#20, #25, #30).
  2. Pick a location or beach (#22, #23, #32).
  3. Read the quick answer: one number or color scale for temperature, temperature by depth, and clarity from chlorophyll (#22, #23, #32).
  4. View a simple map with the glider's current location, path, and dive depth (#20, #30, #32).
  5. Hover or tap tooltips for the plain-language meaning of each measurement (#30).
  6. Switch to a kid-friendly view with a moving glider icon and pictures of sea life (#32).
  7. New operators see hints or warnings instead of only raw numbers (#10). Users new to data portals get guided selection (#13).

### What Needs and Desires Do They Have?
* Plain-language labels, legends, and captions, with no jargon
* Quick-answer cards: one number or a simple color scale
* Tooltips that explain each measurement
* A kid-friendly view with big, clear visuals
* Phone, tablet, laptop, and projector support
* Fast loading on slow satellite or cell connections, and readable in sunlight
* Findable through a search engine

### What Is Their Skill Level?
* Basic phone and computer skills. No coding or ocean science background.

### Candidate Components
| ID | Component | Why this use case needs it | Stories |
|---|---|---|---|
| `MAP` | Deployment Map | Simple map of the glider's path and current location | 20, 30, 32 |
| `HEATMAP` | Environmental & Biological Heatmap | Simple color-scaled view of temperature and plankton by depth | 20, 22, 24, 25, 30 |
| `TIMESERIES` | Engineering Time Series | Shows how deep the glider dives over time | 30 |
| `HEALTH` | Glider Health Panel | Warning indicators and range hints for new operators | 10 |
| `QUICK` | Quick Conditions Card | One number or profile for temperature and clarity | 22, 23, 32 |
| `EXPLAIN` | Plain-Language Layer | Legends, captions, tooltips, and a kid-friendly view | 1, 2, 4, 5, 6, 20, 30, 32 |
| `RESPONSIVE` | Responsive & Lightweight Layout | Mobile, low bandwidth, sunlight, projector | 8, 16, 20, 32 |
| `DISCOVER` | Search Discoverability | Findable through a search engine | 25 |

**Original user stories:** #1, #2, #4, #5, #6, #8, #10, #13, #16, #20, #22, #23, #24, #25, #30, #32


---

# Use Case 4: Summarize Biological & Technical Data from Each Deployment

### Who is the User?
* **Persona/Role:** Carter (6), Policy Analyst; David (21), Head of the Research Lab; Derrick (27), Maintenance Team Boss; Esme (29), Staff at National Institute of Science
* **Context:** Lab leadership, maintenance managers, funders, and policy analysts who need the big picture of each deployment and of the program, backed by observations they can cite.

### What Do They Want to Do with the Tool?
* **Board summary:**
  * Provide deployment summaries to assess economic value
  * Glider summaries with citations for observations (log)
* **Primary Tasks:**
  * See how each mission is going (#21)
  * Track technical error and maintenance trends by time and location (#27)
  * Compare gliders on days deployed, data collected, downtime, costs, and cost per day of useful data (#29)
  * Cite credible observations with their source, date range, and amount of data (#6)
  * Export charts and tables for reports (#6, #29)
* **Operational Workflows:**
  1. Open the overview page on an office computer (#21, #29).
  2. Select a deployment, glider, or time period (#21, #29).
  3. View the deployment summary: days out, distance traveled, health, data collected, and key highlights (#21, #29).
  4. View technical errors on a map and over time (#27).
  5. Compare gliders and time periods, including downtime, operating and repair costs, and cost per day of useful data (#27, #29).
  6. View simple charts with plain-language captions, plus the data source, date range, and amount of data behind each trend (citation log) (#6).
  7. Export figures and tables in one click (#6, #29).

### What Needs and Desires Do They Have?
* Big-picture overview, without detailed plots
* Per-glider summary numbers and cost metrics
* Error trends by time and location
* A citation log for each figure: data source, date range, and amount of data
* Plain-language captions
* One-click export of charts and tables

### What Is Their Skill Level?
* Strong science, finance, or policy background. Comfortable with spreadsheets and charts but not technical in data science. Little time to dig.

### Candidate Components
| ID | Component | Why this use case needs it | Stories |
|---|---|---|---|
| `MAP` | Deployment Map | Shows where technical errors happened | 27 |
| `CONTROLS` | Selection & Filter Controls | Picks deployment, glider, and time period | 21, 29 |
| `EXPLAIN` | Plain-Language Layer | Plain-language chart captions | 6 |
| `SUMMARY` | Deployment Summary Page | Days out, distance, health, data collected, highlights | 21, 29 |
| `PERF` | Program Performance & Cost Metrics | Downtime, costs, cost per day, error trends | 27, 29 |
| `CITE` | Citation Log | Source, date range, and data amount for each figure | 6 |
| `EXPORT` | Figure & Table Export | One-click export for slides and reports | 6, 29 |

**Original user stories:** #6, #21, #27, #29


---

# Use Case 5: Securely Pull or Download Data

### Who is the User?
* **Persona/Role:** Zooey (3), Ocean Conservationist/Drag Queen; Dr. Ellis (7), Marine Biologist; John (12), Principal Investigator (Active Acoustics); Jack (13), Curious Undergrad; Mark (14), Software Developer; Dr. Rivera (15), ER MD & Public Health Specialist; Tim (17), Oceanographer; Nora (28), Researcher; Dakota (31), Graduate Student
* **Context:** Users who take glider data into their own analysis, apps, modules, or reports, or share it with others.

### What Do They Want to Do with the Tool?
* **Board summary:**
  * Viewing/pulling past deployment data
  * Access or download data
* **Primary Tasks:**
  * View and retrieve data from past deployments (#12, #13)
  * Download raw, full-resolution data (#7, #17, #31)
  * Access data through an API (#3, #31)
  * Filter by date, location, depth, and glider (#13, #31)
  * Get metadata: units, timestamps, locations, calibration, processing, and quality flags (#3, #7, #31)
  * Know how often data updates and what attribution it requires (#3)
  * Export data with sensor and quality details to share with others (#15)
  * Pull data for new dashboard modules (#14)
  * Collect data for further analysis (#28)
* **Operational Workflows:**
  1. Read the API and data dictionary documentation (#3, #31).
  2. Choose a deployment on the map (#13).
  3. Select a time range with the time slider, and filter by location, depth, glider, and variable (#13, #31).
  4. Download the selection in CSV, JSON, or netCDF (#3, #13, #31).
  5. Or query the API (#3, #14, #31).
  6. Check sensor, processing, calibration, and quality flag details (#7, #15, #31).
  7. Check operational data (errors, battery) to explain gaps or odd values (#31).
  8. Use the data in R, Python, or an outside app (#3, #7, #17).

### What Needs and Desires Do They Have?
* Raw, full-resolution data export in CSV, JSON, or netCDF
* A documented API, with update frequency and attribution requirements
* A data dictionary covering units, timestamps, locations, calibration, processing, and quality flags
* A map and time slider for selecting data (for less experienced users)
* Operational data available next to science data

### What Is Their Skill Level?
* Ranges from expert programmers (Zooey, Dr. Ellis, Tim, Dakota) to a developer new to building dashboards (Mark), a beginner new to data portals (Jack), and a non-programmer who shares exports with others (Dr. Rivera).

### Candidate Components
| ID | Component | Why this use case needs it | Stories |
|---|---|---|---|
| `MAP` | Deployment Map | Picks a deployment by its trajectory | 13 |
| `CONTROLS` | Selection & Filter Controls | Time slider, date, location, depth, glider, variable | 13, 31 |
| `HEALTH` | Glider Health Panel | Operational data that explains gaps or odd values | 31 |
| `DOWNLOAD` | Data Download | CSV, JSON, or netCDF export of a selection | 3, 7, 13, 15, 17, 28, 31 |
| `API` | Data API | Programmatic access | 3, 14, 31 |
| `DOCS` | Data Dictionary & Documentation | Units, timestamps, update frequency, attribution | 3, 7, 31 |

**Original user stories:** #3, #7, #12, #13, #14, #15, #17, #28, #31


---

# Use Case 6: Assist with Sampling Decisions

### Who is the User?
* **Persona/Role:** Dr. Ellis (7), Marine Biologist; George (11), Principal Investigator; John (12), Principal Investigator (Active Acoustics); Sarah (19), Marine Ecologist
* **Context:** Scientists who watch biological and environmental data during a deployment to decide where the glider should go next, and who pass that decision to the pilot.

### What Do They Want to Do with the Tool?
* **Board summary:**
  * Data for glider deployment plan (telling the glider where to go)
* **Primary Tasks:**
  * Watch zooplankton biomass next to temperature and chlorophyll during a mission (#19)
  * Spot patches, fronts, and features worth revisiting (#11, #19)
  * View depth-resolved sections along the track (#7)
  * Check active acoustic data quality in real time (#12)
  * Compare with previous deployments (#7, #12)
  * Tell the pilot where to send the glider (#19)
* **Operational Workflows:**
  1. Open the current deployment (#11, #19).
  2. View zooplankton biomass, temperature, salinity, chlorophyll, and acoustic data as heatmaps stacked on one screen with a shared time axis (#7, #11, #19).
  3. Read the heatmaps by depth along the glider's track (#7).
  4. Use the time slider and filters for time of day and depth (#7, #12).
  5. Check quality flags on the measurements (#7, #12).
  6. Note the time and location of a feature and send it to the pilot. The dashboard does not control the glider (#19).
  7. After the mission, review patterns by season, year, and depth (#7).

### What Needs and Desires Do They Have?
* Stacked heatmaps of several parameters on one screen with a shared time axis
* Depth-resolved views along the track, not just a map
* Time slider and filters for time of day and depth
* Quality flags and processing details on every measurement
* A way to mark a feature's time and location for the pilot
* No coding needed during a mission

### What Is Their Skill Level?
* Domain experts comfortable reading scientific plots. Some are comfortable with code but don't want to write it mid-mission.

### Candidate Components
| ID | Component | Why this use case needs it | Stories |
|---|---|---|---|
| `MAP` | Deployment Map | Shows where features sit along the track | 11, 19 |
| `LIVE` | Latest Observations Panel | Shows the newest incoming data | 11, 19 |
| `HEATMAP` | Environmental & Biological Heatmap | Stacked depth × time heatmaps of biomass, temperature, salinity, chlorophyll, and acoustics | 7, 11, 12, 19 |
| `CONTROLS` | Selection & Filter Controls | Time slider, time of day, depth, current vs. past deployment | 7, 12 |
| `FEATURE` | Feature Marker | Marks a feature's time and location to send to the pilot | 19 |

**Original user stories:** #7, #11, #12, #19


---

# Component Catalog

● = the use case needs this component. Sorted from most to fewest use cases.

| ID | Component | What it does | UC1 | UC2 | UC3 | UC4 | UC5 | UC6 |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|
| `MAP` | Deployment Map | Glider track, current position, and base for map layers | ● | ● | ● | ● | ● | ● |
| `CONTROLS` | Selection & Filter Controls | Deployment, glider, region/drawn area, date range, season, depth, time of day, day/night, variable | ● | ● | | ● | ● | ● |
| `HEATMAP` | Environmental & Biological Heatmap | Depth against time or distance along the track, colored by value, for environmental and biological data | ● | ● | ● | | | ● |
| `LIVE` | Latest Observations Panel | Newest values with time stamp and data age | ● | ● | | | | ● |
| `HEALTH` | Glider Health Panel | Current battery level, sensor status, errors, warning thresholds (history plotted in `TIMESERIES`) | ● | | ● | | ● | |
| `EXPLAIN` | Plain-Language Layer | Legends, captions, tooltips, kid-friendly view | | ● | ● | ● | | |
| `TIMESERIES` | Engineering Time Series | Battery, sensor status, dive depth, and other engineering data over time, with a time slider | ● | | ● | | | |
| `QUICK` | Quick Conditions Card | One number or profile for temperature and clarity | ● | | ● | | | |
| `RESPONSIVE` | Responsive & Lightweight Layout | Desktop, mobile, low bandwidth, sunlight, projector | ● | | ● | | | |
| `API` | Data API | Programmatic data access | ● | | | | ● | |
| `DOCS` | Data Dictionary & Documentation | Units, timestamps, calibration, update frequency, attribution, developer guide | ● | | | | ● | |
| `OVERLAY` | Context Layers | Moon phase, climate phase, human activity, pollution | | ● | | | | |
| `ANOMALY` | Normal-Range Flags | Marks readings outside the normal range | | ● | | | | |
| `FEATURE` | Feature Marker | Marks a feature's time and location for the pilot | | | | | | ● |
| `DISCOVER` | Search Discoverability | Findable through search engines | | | ● | | | |
| `SUMMARY` | Deployment Summary Page | Days out, distance, health, data collected, highlights | | | | ● | | |
| `PERF` | Program Performance & Cost Metrics | Downtime, costs, cost per day of useful data, error trends | | | | ● | | |
| `CITE` | Citation Log | Source, date range, and data amount for each figure | | | | ● | | |
| `EXPORT` | Figure & Table Export | One-click export of charts and tables | | | | ● | | |
| `DOWNLOAD` | Data Download | CSV, JSON, or netCDF export of a selection | | | | | ● | |
| `MODULE` | Module Framework | Template, registration, and isolation for new views | ● | | | | | |
