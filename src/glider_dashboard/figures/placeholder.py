"""A dashed grey box that stands in for a figure until someone writes it."""
import panel as pn


def placeholder(title, details, height=250):
    return pn.pane.Markdown(
        f"### {title}\n\n{details}",
        height=height,
        styles={"border": "2px dashed #9aa5b1", "border-radius": "8px",
                "background": "#f5f7fa", "padding": "0 16px", "color": "#3e4c59"},
    )
