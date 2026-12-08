"""
The variable picker (a MultiChoice) and the lists of variables it offers.

To add a variable to the dashboard, add one line to one of the two lists
below. Which list you choose decides where its figure appears.
Left: name shown in the picker. Right: variable name in the data.
"""
import panel as pn

HEATMAP_VARIABLES = {               # water-column variables, in data.sci -> heatmap area
    "temperature": "sci_water_temp",
    "salinity": "salinity",
    "density": "sigma0",
    "oxygen": "sci_rinkoii_do",
}

TIMESERIES_VARIABLES = {            # engineering variables, in data.eng -> time-series area
    "battery": "m_battery",
    "amp-hours used": "m_coulomb_amphr_total",
    "depth": "m_depth",
    "pitch": "m_pitch",
    "vacuum": "m_vacuum",
}

DEFAULT_SELECTION = ["temperature", "salinity", "battery"]


def make_variable_picker():
    """One MultiChoice offering every variable in both lists."""
    return pn.widgets.MultiChoice(
        name="Variables",
        options=list(HEATMAP_VARIABLES) + list(TIMESERIES_VARIABLES),
        value=DEFAULT_SELECTION,
    )


def heatmap_variables(selected):
    """Data names of the selected water-column variables, in the order picked."""
    return [HEATMAP_VARIABLES[name] for name in selected if name in HEATMAP_VARIABLES]


def timeseries_variables(selected):
    """Data names of the selected engineering variables, in the order picked."""
    return [TIMESERIES_VARIABLES[name] for name in selected if name in TIMESERIES_VARIABLES]
