"""Variable pickers, and the variables that need a name, units or plot type.

Every variable in the data appears in a picker automatically, with these
defaults:

    Science variables (data.sci)      -> Science picker, drawn as heatmaps
    Engineering variables (data.eng)  -> Engineering picker, drawn as time series
    Profiles picker                   -> every science heatmap variable
    Names and units                   -> as they are in the glider files

The ``SCIENCE`` and ``ENGINEERING`` dictionaries list only the variables that
differ from these defaults. Each entry is keyed by the variable's original
name in the data::

    "original_name": {"name": "Common name", "units": "...", "plot": ..., "cmap": "..."}

    name    shown in the pickers and figure titles
    units   tidier than the file's units ("degc" -> "°C")
    plot    only if different from the default: "heatmap" or "timeseries",
            or None to exclude the variable from the pickers (it stays in the data)
    cmap    colour map name for heatmaps, e.g. "cmo.thermal" (cmocean) or "viridis";
            colormap(name) returns it, or DEFAULT_CMAP if the variable has none

Every key is optional. A variable that isn't listed keeps its original name and
units, uses its group's default plot type and gets ``DEFAULT_CMAP``.

Attributes:
    ECHOGRAM (str): Value the profile picker returns for its "Echogram"
        choice, which isn't a variable.
    DEFAULT_CMAP (str): Colour map for variables without a "cmap".
    SCIENCE (dict): Exceptions for science variables (default: heatmap).
    ENGINEERING (dict): Exceptions for engineering variables (default: time
        series).
    DEFAULT_SCIENCE (list of str): Science variables selected at start-up.
    DEFAULT_ENGINEERING (list of str): Engineering variables selected at
        start-up.
    DEFAULT_PROFILES (list of str): Profile choices selected at start-up.
"""
import cmocean  # noqa: F401  (registers the "cmo.*" colour map names with Matplotlib; hvPlot accepts them too)
import panel as pn

# Starting selections, by original name
DEFAULT_SCIENCE = ["sci_water_temp", "salinity", "sci_rinkoii_do"]
DEFAULT_ENGINEERING = ["m_battery"]
DEFAULT_PROFILES = ["sci_water_temp", "salinity", "sci_rinkoii_do"]
DEFAULT_CMAP = "viridis"   # for variables without a "cmap" below
ECHOGRAM = "echogram"      # an extra choice in the profile picker that isn't a variable

"""
SCIENCE (data.sci): default plot type is "heatmap"
"""
SCIENCE = {

    "sci_water_temp":              {"name": "Temperature", "units": "°C", "cmap": "cmo.thermal"},
    "salinity":                    {"name": "Salinity", "units": "PSU", "cmap": "cmo.haline"},
    "sci_rinkoii_do":              {"name": "Oxygen", "units": "% sat.", "cmap": "cmo.oxy"},
    "sci_flbbcd_chlor_units":      {"name": "Chlorophyll", "units": "µg/L", "cmap": "cmo.algae"},
    "sci_flbbcd_cdom_units":       {"name": "CDOM", "units": "ppb", "cmap": "cmo.matter"},
    "sci_echodroid_sv":            {"name": "Echo Sv", "units": "dB", "plot": "timeseries"},
    "sci_echodroid_sa":            {"name": "Echo Sa", "units": "dB", "plot": "timeseries"},
    "sci_echodroid_ctrmass":       {"name": "Echo centre of mass", "units": "m", "plot": "timeseries"},
    "sci_echodroid_eqarea":        {"name": "Echo equivalent area", "units": "m", "plot": "timeseries"},
    "sci_echodroid_inertia":       {"name": "Echo inertia", "units": "m⁻²", "plot": "timeseries"},
    "sci_echodroid_aggindex":      {"name": "Echo aggregation index", "units": "m⁻¹", "plot": "timeseries"},
    "sci_echodroid_propocc":       {"name": "Echo proportion occupied", "units": "%", "plot": "timeseries"},
    "sci_solocam_image_files":     {"name": "Camera images", "units": "count", "plot": "timeseries"},
    "sci_solocam_free_disk_space": {"name": "Camera free disk", "units": "GB", "plot": "timeseries"},
    # excluded
    "sci_m_present_secs_into_mission": {"plot": None},
}

"""
ENGINEERING (data.eng): default plot type is "timeseries"
"""
ENGINEERING = {
    "m_battery":                    {"name": "Battery voltage", "units": "V"},
    "m_coulomb_amphr_total":        {"name": "Amp-hours used", "units": "Ah"},
    "m_vacuum":                     {"name": "Internal vacuum", "units": "inHg"},
    # excluded (the map uses the positions directly)
    "m_lat":                        {"plot": None},
    "m_lon":                        {"plot": None},
    "m_gps_lat":                    {"plot": None},
    "m_gps_lon":                    {"plot": None},
    "c_wpt_lat":                    {"plot": None},
    "c_wpt_lon":                    {"plot": None},
    "m_raw_altitude":               {"plot": None},
}



"""Lookups."""
def entry(name):
    """The dictionary entry for a variable, or {} if it isn't listed."""
    if name in SCIENCE:
        return SCIENCE[name]
    return ENGINEERING.get(name, {})


def plot_type(name, data):
    """'heatmap', 'timeseries', or None if the variable is excluded."""
    default = "heatmap" if name in data.sci else "timeseries"
    return entry(name).get("plot", default)


def common_name(name):
    """'sci_water_temp' -> 'Temperature'. Unlisted variables keep their original name."""
    return entry(name).get("name", name)


def units(name, data):
    """Units from the dictionary, otherwise the file's units."""
    return entry(name).get("units", data.get(name).attrs.get("units", ""))

def colormap(name):
    """Colour map name for a heatmap of this variable: 'sci_water_temp' -> 'cmo.thermal'."""
    return entry(name).get("cmap", DEFAULT_CMAP)

def label(name, data):
    """'sci_water_temp' -> 'Temperature (°C)', for titles and axes."""
    u = units(name, data)
    if u:
        return f"{common_name(name)} ({u})"
    return common_name(name)


"""Pickers: each shows common names and returns original names."""
def picker_options(names, listed):
    """Build a picker's options: common names shown, original names returned.

    Args:
        names (list of str): Original names of the variables to offer.
        listed (dict): ``SCIENCE`` or ``ENGINEERING``. Variables listed there
            come first, in the dictionary's order; the rest follow in the
            order of ``names``.

    Returns:
        dict: ``{common name: original name}`` for every name in ``names``.
    """
    options = {}
    for name in listed:
        if name in names:
            options[common_name(name)] = name
    for name in names:
        if name not in listed:
            options[common_name(name)] = name
    return options


def make_science_picker(data):
    """Create the Science picker.

    Offers every science variable that isn't excluded, whatever its plot type.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        panel.widgets.MultiChoice: The picker, starting with
        ``DEFAULT_SCIENCE``. Its ``value`` is a list of original names.
    """
    names = []
    for name in data.sci.data_vars:
        if plot_type(name, data) is not None:
            names.append(name)
    return pn.widgets.MultiChoice(name="Science", options=picker_options(names, SCIENCE),
                                  value=DEFAULT_SCIENCE)


def make_engineering_picker(data):
    """Create the Engineering picker.

    Offers every engineering variable that isn't excluded, whatever its plot
    type.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        panel.widgets.MultiChoice: The picker, starting with
        ``DEFAULT_ENGINEERING``. Its ``value`` is a list of original names,
        and ``ECHOGRAM`` when "Echogram" is picked.
    """
    names = []
    for name in data.eng.data_vars:
        if plot_type(name, data) is not None:
            names.append(name)
    return pn.widgets.MultiChoice(name="Engineering", options=picker_options(names, ENGINEERING),
                                  value=DEFAULT_ENGINEERING)


def make_profile_picker(data):
    """Create the "Profiles (latest dive)" picker.

    Offers every science variable drawn as a heatmap, plus "Echogram".

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        panel.widgets.MultiChoice: The picker, staxrting with
        ``DEFAULT_PROFILES``. Its ``value`` is a list of original names.
    """
    names = []
    for name in data.sci.data_vars:
        if plot_type(name, data) == "heatmap":
            names.append(name)
    options = picker_options(names, SCIENCE)
    options["Echogram"] = ECHOGRAM  # convert to common name
    return pn.widgets.MultiChoice(name="Profiles (latest dive)", options=options,
                                  value=DEFAULT_PROFILES)
