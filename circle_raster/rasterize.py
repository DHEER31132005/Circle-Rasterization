"""Rasterize a circle onto the grid using a nearest-neighbour rule.

Definition used by this project
-------------------------------
A grid point *represents* a circle when it is the grid point nearest to at
least one point on the circle's perimeter.

The perimeter is sampled densely enough that consecutive samples are at most
half a grid cell apart. Every grid point the circle passes close to is then
the nearest point of some sample, so the rule cannot skip over part of the
circle. The result is always non-empty and forms a connected ring of cells.

Each sample's nearest grid point is found in constant time by rounding its
grid index coordinates, so the whole rasterization is O(number of samples).
"""

import math
from typing import Set, Tuple

from . import config
from .geometry import Circle, Point, distance
from .grid import CellIndex, Grid


def sample_count(radius: float, spacing: float) -> int:
    """Number of perimeter samples for a circle of the given radius in pixels."""
    circumference = 2.0 * math.pi * radius
    needed = math.ceil(circumference * config.ARC_SAMPLES_PER_CELL / spacing)
    return max(config.MIN_ARC_SAMPLES, needed)


def nearest_cells_on_circle(grid: Grid, circle: Circle) -> Set[CellIndex]:
    """Set of grid points that are the nearest grid point to some point on the circle."""
    if circle.radius <= 0:
        # A degenerate circle represents only its own centre.
        return {grid.nearest_index(circle.cx, circle.cy)}

    samples = sample_count(circle.radius, grid.spacing)
    cells: Set[CellIndex] = set()
    for k in range(samples):
        x, y = circle.point_at(2.0 * math.pi * k / samples)
        cells.add(grid.nearest_index(x, y))
    return cells


def bound_radii(grid: Grid, center: Point, cells: Set[CellIndex]) -> Tuple[float, float]:
    """Inner and outer radii, in canvas pixels, of the ring of grid points about a centre.

    The inner radius is the distance to the closest selected point and the
    outer radius is the distance to the farthest selected point.
    """
    if not cells:
        raise ValueError("at least one cell is required to measure bounds")
    distances = [distance(center, grid.cell_position(cell)) for cell in cells]
    return min(distances), max(distances)
