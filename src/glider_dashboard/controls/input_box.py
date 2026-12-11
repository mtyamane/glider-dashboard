"""
Input boxes for typing exact time value or depth value in the dashboard sidebar.

    time_box = make_time_input_box(time_slider)     # start/end calendar pickers
    depth_box = make_depth_input_box(depth_slider)  # min/max depth number boxes

Each has two boxes, an Apply button and a red error note. Dragging the slider
fills the boxes; clicking Apply checks the boxes and moves the slider.
"""

import panel as pn
import param


def check_time_range(start, end):
    """Checking the input of the Time_input box is valid.

    Input: start -> the input of the start time.
            end -> the input of the end time.

    Output: Pass the time if valid or rasing Error message to crossbonding error.

    """
    if start is None:
        raise ValueError("Please choose a start time.")
    if end is None:
        raise ValueError("Please choose an end time.")
    if start >= end:
        raise ValueError("Start time must be earlier than end time.")
    return (start, end)


def check_depth_range(min_depth, max_depth):
    """Checking the input of the depth inputbox is valid."""
    if min_depth is None or max_depth is None:
        raise ValueError("Please enter both a min and a max depth.")
    if min_depth >= max_depth:
        raise ValueError("Min depth must be shallower than max depth.")
    return (min_depth, max_depth)


class RangeInputBox:
    """Two boxes, an Apply button and an error note, linked to one range slider."""

    def __init__(self, slider, low_box, high_box, check):
        self.slider = slider
        self.low_box = low_box
        self.high_box = high_box
        self.apply_button = pn.widgets.Button(name="Apply", button_type="primary")
        self.error = pn.pane.Alert("", alert_type="danger", visible=False)
        self._check = check  # check_time_range or check_depth_range

        self._show_range(slider.value)  # start with the slider's range
        slider.param.watch(self._on_slider_change, "value")  # slider -> boxes
        self.apply_button.on_click(lambda event: self.apply())  # boxes -> slider

    def apply(self):
        """Move the slider to the boxes' values; show an error if they're invalid."""
        try:
            new_range = self._check(self.low_box.value, self.high_box.value)
        except ValueError as err:
            self.error.object = str(err)
            self.error.visible = True
            return False

        self.error.visible = False
        # value_throttled is what the figures listen to, and it is read-only
        with param.edit_constant(self.slider):
            self.slider.param.update(value=new_range, value_throttled=new_range)
        return True

    def _show_range(self, value_range):
        """Put a (low, high) range into the two boxes."""
        self.low_box.value, self.high_box.value = value_range

    def _on_slider_change(self, event):
        """Follow the slider while it is dragged, and hide any old error."""
        self._show_range(event.new)
        self.error.visible = False

    def __panel__(self):
        """Layout Panel shows: boxes side by side, then Apply, then the error."""
        return pn.Column(
            pn.Row(self.low_box, self.high_box), self.apply_button, self.error
        )


def make_time_input_box(time_slider):
    """Start and end calendar pickers (UTC, 24-hour) for the time slider."""
    settings = {
        "start": time_slider.start,
        "end": time_slider.end,
        "enable_seconds": False,
        "military_time": True,
    }
    start_box = pn.widgets.DatetimePicker(name="Start time (UTC)", **settings)
    # TODO: Look into formatting the "End time (UTC)" input box calendar nicely in the sidebar
    end_box = pn.widgets.DatetimePicker(name="End time (UTC)", **settings)
    return RangeInputBox(time_slider, start_box, end_box, check_time_range)


def make_depth_input_box(depth_slider):
    """Min and max depth number boxes (meters) for the depth slider."""
    settings = {"start": depth_slider.start, "end": depth_slider.end}
    # TODO: Look into formatting cleaner floats in the depth input boxes
    min_box = pn.widgets.FloatInput(name="Min depth (m)", **settings)
    max_box = pn.widgets.FloatInput(name="Max depth (m)", **settings)
    return RangeInputBox(depth_slider, min_box, max_box, check_depth_range)
