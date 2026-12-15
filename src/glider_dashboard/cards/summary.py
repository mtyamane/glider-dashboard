"""Deployment summary cards.

These cover all the data they are given; app.py always passes the whole
deployment, whatever the time slider is set to. The section is four cards
(status, days at sea, distance and dives) above a dial of the battery left.

Each card is one function that returns ``card(title, value, format, detail)``
(see ``cards.common.card``). To add a card, write a function and add it to
``summary_cards()`` at the bottom. To drop a card's detail line, delete its
``detail=...`` argument.

Attributes:
    LOST_COMMS_HOURS (float): While the glider is at sea, the status says
        "Lost comms" once there has been no data for this many hours.
"""
import pandas as pd
import panel as pn

from cards.generic import (
    battery_gauge,
    card,
    distance_km,
    gps_fixes,
    hours,
    now_or_clock,
    surfacing_times,
)

LOST_COMMS_HOURS = 24   # threshold before notifying "Lost Comms"


def status_card(data, now, recovered):
    """Make the "Status" card.

    Active, Recovered, or Lost Comms.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        now (str or pandas.Timestamp or None): The time to measure from;
            None means the real clock (see ``now_or_clock``).
        recovered (bool): True once the deployment is over.

    Returns:
        panel.Card: The card (see ``cards.common.card``). "Lost comms" means
        no data for ``LOST_COMMS_HOURS`` while not recovered.
    """
    last = pd.Timestamp(data.eng.time.values[-1])
    if recovered:
        return card("Status", "Recovered", detail=f"last data: {last:%b %d %H:%M} UTC")
    silent = hours(now_or_clock(now) - last)
    if silent > LOST_COMMS_HOURS:
        return card("Status", "Lost Comms", detail=f"no data for {silent:.0f} h")
    return card("Status", "Active", detail=f"last data: {last:%b %d %H:%M} UTC")


def days_at_sea_card(data, now, recovered):
    """Make the "Days at sea" card.

    Time since the first data. Counts to now while at sea, or to the last data
    once recovered.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        now (str or pandas.Timestamp or None): The time to measure from;
            None means the real clock (see ``now_or_clock``).
        recovered (bool): True once the deployment is over; the count then
            stops at the last data instead of now.

    Returns:
        panel.Card: The card (see ``cards.common.card``).
    """
    start = pd.Timestamp(data.eng.time.values[0])
    end = pd.Timestamp(data.eng.time.values[-1]) if recovered else now_or_clock(now)
    end_text = f"{end:%b %d %H:%M}" if recovered else "now"
    return card("Days at Sea", hours(end - start) / 24, "{value:.1f} Days",
                detail=f"{start:%b %d %H:%M} to {end_text}")


def distance_card(data):
    """Make the "Distance" card.

    Distance travelled along the GPS fixes. The detail line adds the
    straight-line distance from the first fix to the latest.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        panel.Card: The card (see ``cards.common.card``).
    """
    fixes = gps_fixes(data)
    if len(fixes) < 2:
        return card("Distance", None, detail="not enough GPS fixes")
    steps = distance_km(fixes.lat.values[:-1], fixes.lon.values[:-1], fixes.lat.values[1:], fixes.lon.values[1:])
    straight = distance_km(fixes.lat.iloc[0], fixes.lon.iloc[0], fixes.lat.iloc[-1], fixes.lon.iloc[-1])
    return card("Distance", steps.sum(), "{value:.0f} km",
                detail=f"{straight:.0f} km start to last fix")


def dives_card(data):
    """Make the "Dives" card.

    The number of dives. The detail line adds the number of surfacings
    and the median time between them.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.

    Returns:
        panel.Card: The card (see ``cards.common.card``).
    """
    surfacings = surfacing_times(data)
    detail = f"{len(surfacings)} surfacings"
    if len(surfacings) > 1:
        detail += f", about every {hours(surfacings.diff().median()):.1f} h"

    # NOTE: if you want num_surfacings, add: detail=detail
    return card("Dives", len(data.dives()), "{value:.0f} dives")


def summary_cards(data, now=None, recovered=False):
    """Make the deployment summary.

    Args:
        data (GliderData): The glider data, from ``glider_data.load_glider``.
        now (str or pandas.Timestamp or None): The time to measure from;
            None means the real clock (see ``now_or_clock``).
        recovered (bool): True once the deployment is over. Defaults to
            False.

    Returns:
        panel.Column: The cards, two to a row, with the battery dial below.
    """
    cards = pn.GridBox(
        status_card(data, now, recovered),
        days_at_sea_card(data, now, recovered),
        distance_card(data),
        dives_card(data),
        ncols=2,
    )
    return pn.Column(cards, battery_gauge(data, "Battery Left"))
