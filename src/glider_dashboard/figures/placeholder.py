"""Placeholder box that stands in for a figure until someone writes it.

The box is a dashed grey Markdown pane with a heading and a short message.
Figure functions also use it to show input errors and "no data" messages in
place of a plot.
"""
import panel as pn

from figures.constants import PLACEHOLDER_STYLE, SHORT_HEIGHT


def placeholder(title, details, height=SHORT_HEIGHT):
    """Create a dashed grey box with a heading and a message.

    Args:
        title (str): Heading shown at the top of the box.
        details (str): Message shown under the heading. Markdown is allowed.
        height (int): Height of the box in pixels. Defaults to
            ``SHORT_HEIGHT``.

    Returns:
        panel.pane.Markdown: The box, ready to place in a Panel layout.
    """
    return pn.pane.Markdown(
        f"### {title}\n\n{details}",
        height=height,
        styles=PLACEHOLDER_STYLE,
    )
