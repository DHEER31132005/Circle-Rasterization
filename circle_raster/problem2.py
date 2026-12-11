"""Problem 2: best-fit circle through user-selected grid points.

Controls
    Click a grid point to toggle it between gray and blue.
    G   show the least-squares circle through the selected points.
    C   clear the grid and the fitted curve.
    E   extra credit: show the least-squares ellipse through the selected points.

The fit is computed in grid index coordinates, then converted to canvas pixels
for drawing, so the grid stays the single source of truth for the points.
"""

import math
from typing import Set

from . import config
from .fitting import fit_circle, fit_ellipse
from .geometry import distance
from .grid import CellIndex, Grid
from .window import GridWindow

_TAG_FIT = "fit"

_STATUS_IDLE = "Click grid points to select them. G: best-fit circle. E: ellipse. C: clear."
_STATUS_NOT_ENOUGH = "Select at least three grid points that are not in a straight line."
_STATUS_NOT_ELLIPSE = "Select at least five points that outline an ellipse."


class BestFitApp(GridWindow):
    """Interactive best-fit circle over selected grid points."""

    def __init__(self) -> None:
        super().__init__(config.TITLE_PROBLEM_2, Grid())
        self._selected: Set[CellIndex] = set()
        self.canvas.bind("<ButtonPress-1>", self._on_click)
        self.root.bind("<KeyPress>", self._on_key)
        self.canvas.focus_set()
        self.set_status(_STATUS_IDLE)

    def _on_click(self, event) -> None:
        cell = self.grid.nearest_index(event.x, event.y)
        cell_x, cell_y = self.grid.cell_position(cell)
        tolerance = self.grid.spacing * config.CLICK_TOLERANCE_CELLS
        if distance((event.x, event.y), (cell_x, cell_y)) > tolerance:
            return  # the click missed every grid point

        if cell in self._selected:
            self._selected.remove(cell)
            self.set_point_color(cell, config.COLOR_GRID_POINT)
        else:
            self._selected.add(cell)
            self.set_point_color(cell, config.COLOR_SELECTED_POINT)
        self.clear_tag(_TAG_FIT)

    def _on_key(self, event) -> None:
        key = (event.char or "").lower()
        if key == "g":
            self._show_best_fit_circle()
        elif key == "e":
            self._show_best_fit_ellipse()
        elif key == "c":
            self._clear()

    def _show_best_fit_circle(self) -> None:
        self.clear_tag(_TAG_FIT)
        circle = fit_circle(self._selected_index_points())
        if circle is None:
            self.set_status(_STATUS_NOT_ENOUGH)
            return
        center = self.grid.index_to_canvas(circle.cx, circle.cy)
        self.draw_circle(
            center,
            circle.radius * self.grid.spacing,
            config.COLOR_FIT_CIRCLE,
            config.FIT_PEN,
            _TAG_FIT,
        )
        self.set_status(
            "Best-fit circle: centre (%.2f, %.2f) grid units, radius %.2f grid units."
            % (circle.cx, circle.cy, circle.radius)
        )

    def _show_best_fit_ellipse(self) -> None:
        self.clear_tag(_TAG_FIT)
        ellipse = fit_ellipse(self._selected_index_points())
        if ellipse is None:
            self.set_status(_STATUS_NOT_ELLIPSE)
            return
        outline_index = ellipse.outline(config.ELLIPSE_OUTLINE_SEGMENTS)
        outline = [self.grid.index_to_canvas(x, y) for x, y in outline_index]
        self.draw_polyline(outline, config.COLOR_FIT_CIRCLE, config.FIT_PEN, _TAG_FIT)
        self.set_status(
            "Best-fit ellipse: semi-axes %.2f and %.2f grid units, angle %.1f degrees."
            % (
                ellipse.semi_major,
                ellipse.semi_minor,
                math.degrees(ellipse.angle) % 180.0,
            )
        )

    def _clear(self) -> None:
        self._selected.clear()
        self.reset_points()
        self.clear_tag(_TAG_FIT)
        self.set_status(_STATUS_IDLE)

    def _selected_index_points(self):
        """Selected grid points as (column, row) pairs, which is what the fitting code expects."""
        return [(float(col), float(row)) for col, row in self._selected]
