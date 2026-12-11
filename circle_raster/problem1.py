"""Problem 1: rasterized circle selection.

Interaction
    Press the left button to set the centre, drag to set the radius, and
    release to finish. On release the drag preview is erased, the grid points
    nearest to the circle turn blue, and three circles are drawn:

    * the user's circle, thick and blue;
    * the inner and outer circles bounding the highlighted points, thin and red.

    Pressing and dragging again resets the grid to gray and starts a new circle.
"""

from enum import Enum, auto
from typing import Optional, Tuple

from . import config
from .geometry import Circle, distance
from .grid import Grid
from .rasterize import bound_radii, nearest_cells_on_circle
from .window import GridWindow


class _State(Enum):
    IDLE = auto()       # nothing drawn yet
    DRAGGING = auto()   # button held, radius following the mouse
    SHOWING = auto()    # result on screen, waiting for the next drag


_TAG_PREVIEW = "preview"
_TAG_RESULT = "result"

_STATUS_IDLE = "Press and drag on the canvas to draw a circle."
_STATUS_DRAGGING = "Release the mouse button to see the nearest grid points."
_STATUS_SHOWING = "Press and drag again to start a new circle."


class CircleRasterizerApp(GridWindow):
    """Interactive rasterized circle selection."""

    def __init__(self) -> None:
        super().__init__(config.TITLE_PROBLEM_1, Grid())
        self._state = _State.IDLE
        self._center: Optional[Tuple[float, float]] = None
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.set_status(_STATUS_IDLE)

    def _on_press(self, event) -> None:
        if self._state is _State.SHOWING:
            self._reset()
        self._center = (float(event.x), float(event.y))
        self._state = _State.DRAGGING
        self.set_status(_STATUS_DRAGGING)

    def _on_drag(self, event) -> None:
        if self._state is not _State.DRAGGING or self._center is None:
            return
        circle = self._circle_to(event.x, event.y)
        self.clear_tag(_TAG_PREVIEW)
        self.draw_circle(
            circle.center,
            circle.radius,
            config.COLOR_PREVIEW_CIRCLE,
            config.THICK_PEN,
            _TAG_PREVIEW,
            dash=(4, 4),
        )

    def _on_release(self, event) -> None:
        if self._state is not _State.DRAGGING or self._center is None:
            return
        self.clear_tag(_TAG_PREVIEW)
        circle = self._circle_to(event.x, event.y)
        self._show_result(circle)
        self._state = _State.SHOWING
        self.set_status(_STATUS_SHOWING)

    def _circle_to(self, x: float, y: float) -> Circle:
        """Circle whose centre is the press point and whose boundary passes through (x, y)."""
        cx, cy = self._center
        return Circle(cx, cy, distance((cx, cy), (float(x), float(y))))

    def _show_result(self, circle: Circle) -> None:
        cells = nearest_cells_on_circle(self.grid, circle)
        for cell in cells:
            self.set_point_color(cell, config.COLOR_SELECTED_POINT)

        inner, outer = bound_radii(self.grid, circle.center, cells)
        self.draw_circle(
            circle.center, circle.radius, config.COLOR_USER_CIRCLE, config.THICK_PEN, _TAG_RESULT
        )
        self.draw_circle(
            circle.center, inner, config.COLOR_BOUND_CIRCLE, config.THIN_PEN, _TAG_RESULT
        )
        self.draw_circle(
            circle.center, outer, config.COLOR_BOUND_CIRCLE, config.THIN_PEN, _TAG_RESULT
        )

    def _reset(self) -> None:
        self.clear_tag(_TAG_RESULT)
        self.reset_points()
        self._state = _State.IDLE
        self._center = None
