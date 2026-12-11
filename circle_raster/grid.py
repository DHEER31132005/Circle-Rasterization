"""The discrete grid model.

Two coordinate spaces are used throughout the project:

* Canvas space: continuous pixel coordinates of the window. Mouse input and
  circle geometry live here, and the centre of a circle is never snapped.
* Grid space: index coordinates (column, row) of the grid points, each an
  integer from 0 to size - 1. Nearest-neighbour logic and the best-fit
  computation for Problem 2 work here.

Keeping these spaces separate is what lets a circle sit between grid points.
"""

import math
from typing import Iterator, Tuple

from . import config
from .geometry import Point

CellIndex = Tuple[int, int]  # (column, row)


class Grid:
    """A square lattice of grid points laid over the canvas."""

    def __init__(
        self,
        size: int = config.GRID_SIZE,
        margin: float = config.GRID_MARGIN,
        span: float = config.GRID_SPAN,
    ) -> None:
        if size < 2:
            raise ValueError("a grid needs at least two points per side")
        self.size = size
        self.margin = margin
        self.spacing = span / (size - 1)

    def cells(self) -> Iterator[CellIndex]:
        """Iterate over every grid index, row by row."""
        for row in range(self.size):
            for col in range(self.size):
                yield (col, row)

    def cell_position(self, cell: CellIndex) -> Point:
        """Canvas position of a grid point."""
        col, row = cell
        return self.index_to_canvas(col, row)

    def index_to_canvas(self, col: float, row: float) -> Point:
        """Map (possibly fractional) grid index coordinates to canvas pixels."""
        return (self.margin + col * self.spacing, self.margin + row * self.spacing)

    def canvas_to_index(self, x: float, y: float) -> Point:
        """Map canvas pixels to (possibly fractional) grid index coordinates."""
        return ((x - self.margin) / self.spacing, (y - self.margin) / self.spacing)

    def nearest_index(self, x: float, y: float) -> CellIndex:
        """Grid point nearest to a canvas position, clamped to the grid."""
        col, row = self.canvas_to_index(x, y)
        return (self._clamp(col), self._clamp(row))

    def _clamp(self, value: float) -> int:
        # Rounding half up with floor keeps the result deterministic at exact midpoints.
        rounded = math.floor(value + 0.5)
        return min(max(rounded, 0), self.size - 1)
