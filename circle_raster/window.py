"""Shared Tkinter window: a square drawing area holding the 20x20 grid, plus a status line.

Tkinter ships with the Python standard library, so the project needs no
third-party packages. Only this module and the two problem modules import it,
which keeps the geometry, grid, and fitting code testable without a display.
"""

import tkinter as tk
from typing import Dict, Optional, Sequence

from . import config
from .geometry import Point
from .grid import CellIndex, Grid


class GridWindow:
    """A window showing the grid of points. Problem applications subclass this."""

    def __init__(self, title: str, grid: Grid) -> None:
        self.grid = grid
        self._root = tk.Tk()
        self._root.title(title)
        self._root.resizable(False, False)

        self._canvas = tk.Canvas(
            self._root,
            width=config.WINDOW_SIZE,
            height=config.WINDOW_SIZE,
            bg=config.COLOR_BACKGROUND,
            highlightthickness=0,
        )
        self._canvas.pack()

        self._status = tk.StringVar(master=self._root, value="")
        tk.Label(self._root, textvariable=self._status, anchor="w").pack(
            fill="x", padx=8, pady=6
        )

        self._point_items: Dict[CellIndex, int] = {}
        self._draw_grid()

    @property
    def root(self) -> tk.Tk:
        return self._root

    @property
    def canvas(self) -> tk.Canvas:
        return self._canvas

    def run(self) -> None:
        """Enter the Tkinter event loop. Blocks until the window is closed."""
        self._root.mainloop()

    def set_status(self, text: str) -> None:
        self._status.set(text)

    def set_point_color(self, cell: CellIndex, color: str) -> None:
        self._canvas.itemconfigure(self._point_items[cell], fill=color)

    def reset_points(self) -> None:
        """Return every grid point to the default gray."""
        for cell in self._point_items:
            self.set_point_color(cell, config.COLOR_GRID_POINT)

    def draw_circle(
        self,
        center: Point,
        radius: float,
        color: str,
        width: int,
        tag: str,
        dash: Optional[Sequence[int]] = None,
    ) -> Optional[int]:
        """Draw a circle outline. Circles of zero or negative radius are skipped."""
        if radius <= 0.0:
            return None
        cx, cy = center
        options = {"outline": color, "width": width, "tags": (tag,)}
        if dash:
            options["dash"] = tuple(dash)
        return self._canvas.create_oval(
            cx - radius, cy - radius, cx + radius, cy + radius, **options
        )

    def draw_polyline(
        self,
        points: Sequence[Point],
        color: str,
        width: int,
        tag: str,
    ) -> int:
        """Draw a connected line through the given canvas points."""
        flat = [coordinate for point in points for coordinate in point]
        return self._canvas.create_line(*flat, fill=color, width=width, tags=(tag,))

    def clear_tag(self, tag: str) -> None:
        self._canvas.delete(tag)

    def _draw_grid(self) -> None:
        radius = config.POINT_RADIUS
        for cell in self.grid.cells():
            x, y = self.grid.cell_position(cell)
            item = self._canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill=config.COLOR_GRID_POINT,
                outline="",
                tags=("point",),
            )
            self._point_items[cell] = item
