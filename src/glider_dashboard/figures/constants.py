"""Shared settings for the dashboard's figures.

Attributes:
    DATA_DIR (str): Folder holding the glider files (sbd/, tbd/ and cache/).
        Used by app.py and by the figure previews.
    DEPLOY_START (str): Data before this time is left out.
    GAP (pandas.Timedelta): Time series don't join readings further apart
        than this, so outages show as gaps.
    TALL_HEIGHT (int): Height in pixels of tall figures.
    SHORT_HEIGHT (int): Height in pixels of short figures.
    HEATMAP_FIGSIZE (tuple of float): Matplotlib size (width, height) of each
        heatmap, in inches.
    LINE_COLOR (str): Color of the time-series lines, profile lines and dots,
        and the map track.
    FIX_COLOR (str): Color of the GPS fixes on the map.
    FIRST_COLOR (str): Color of the map's first-fix marker.
    LAST_COLOR (str): Color of the map's last-fix marker.
    OUTLINE_COLOR (str): Outline of the map's first- and last-fix markers.
    DEPTH_CMAP (str): Color map for anything colored by depth (the T-S
        diagram); reversed so shallow water is yellow.
    PLACEHOLDER_STYLE (dict): CSS for the dashed placeholder box.
    LINE_WIDTH (float): Width of lines.
    TRACK_ALPHA (float): Opacity of the map track (0 = invisible, 1 = solid).
    POINT_SIZE (int): Size of the points in scatter plots.
    HEATMAP_POINT_SIZE (int): Size of the dots in the Matplotlib heatmap
        (Matplotlib ``s``, in points squared).
    DEPTH_PADDING (float): Room left above and below the glider's depth range
            on the profiles and echogram, as a fraction of that range.
    FIX_SIZE (int): Size of the GPS fixes on the map.
    MARKER_SIZE (int): Size of the map's first- and last-fix markers.
"""
import pandas as pd

"""Data constants."""
DATA_DIR = "data"                     # folder with sbd/, tbd/ and cache/
DEPLOY_START = "2025-04-17 18:00"     # ignore data before this time



"""Time constants.

Break the line where readings are further apart than this, so outages show
as a gap instead of a straight line.
""" 
GAP = pd.Timedelta("1h")



"""Heights and figure sizes"""
TALL_HEIGHT = 480                     # map, T-S diagram, profiles, echogram (pixels)
SHORT_HEIGHT = 240                    # time series, placeholder boxes (pixels)
HEATMAP_FIGSIZE = (8, 3)              # Matplotlib heatmap (inches)



"""Colors."""
LINE_COLOR = "black"                  # time series, profiles, map track
FIX_COLOR = "navy"                    # GPS fixes on the map
FIRST_COLOR = "limegreen"             # map: first fix
LAST_COLOR = "red"                    # map: last fix
OUTLINE_COLOR = "black"               # map: outline of the first/last markers
DEPTH_CMAP = "viridis_r"              # colored by depth (T-S diagram)
PLACEHOLDER_STYLE = {"border": "2px dashed #9aa5b1",
                     "border-radius": "8px",
                     "background": "#f5f7fa",
                     "padding": "0 16px",
                     "color": "#3e4c59"}



"""Lines and markers."""
LINE_WIDTH = 1                        # time series, profiles, map track (pixels)
TRACK_ALPHA = 0.6                     # map track opacity
POINT_SIZE = 3                        # points
HEATMAP_POINT_SIZE = 2                # Matplotlib heatmap dots (points squared)
DEPTH_PADDING = 0.05                  # profiles and echogram: 5% of the depth range at each end
FIX_SIZE = 6                          # map GPS fixes
MARKER_SIZE = 14                      # map first/last markers
