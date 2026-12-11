"""Application-wide constants.

Tunable values live here so that no magic numbers are scattered through the code.
"""

# --- Grid -------------------------------------------------------------------
GRID_SIZE = 20                  # grid points per row and per column
GRID_MARGIN = 60                # pixels from the window edge to the first grid point
GRID_SPAN = 480                 # pixels from the first to the last grid point

# --- Window -----------------------------------------------------------------
WINDOW_SIZE = 600               # square drawing area, in pixels
TITLE_PROBLEM_1 = "Problem 1 - Rasterized Circle"
TITLE_PROBLEM_2 = "Problem 2 - Best-Fit Circle"

# --- Colors -----------------------------------------------------------------
COLOR_BACKGROUND = "white"
COLOR_GRID_POINT = "#b0b0b0"
COLOR_SELECTED_POINT = "blue"
COLOR_USER_CIRCLE = "blue"
COLOR_BOUND_CIRCLE = "red"
COLOR_FIT_CIRCLE = "red"
COLOR_PREVIEW_CIRCLE = "#8fb0ec"

# --- Pen widths and sizes, in pixels -------------------------------------
POINT_RADIUS = 4
THICK_PEN = 4
THIN_PEN = 1
FIT_PEN = 3

# --- Algorithm tuning -----------------------------------------------------
# Samples taken along the circle per grid spacing of arc length. Two samples per
# cell means consecutive samples are at most half a cell apart, so no grid point
# that the circle passes near can be skipped.
ARC_SAMPLES_PER_CELL = 2
MIN_ARC_SAMPLES = 16

# A click selects a grid point only if it lands within this fraction of the
# grid spacing from that point.
CLICK_TOLERANCE_CELLS = 0.5

# Number of straight segments used to draw a fitted ellipse.
ELLIPSE_OUTLINE_SEGMENTS = 180

# Values smaller than this are treated as zero in numerical code.
TOLERANCE = 1e-9
