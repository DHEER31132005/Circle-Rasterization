"""Tests for the grid model and nearest-neighbour circle rasterization."""

import math
import unittest

from circle_raster.geometry import Circle, distance
from circle_raster.grid import Grid
from circle_raster.rasterize import bound_radii, nearest_cells_on_circle, sample_count


class GridTests(unittest.TestCase):
    def setUp(self):
        self.grid = Grid(size=20, margin=60, span=480)

    def test_spacing_matches_span(self):
        self.assertAlmostEqual(self.grid.spacing, 480 / 19)

    def test_cell_position_round_trip(self):
        for cell in self.grid.cells():
            x, y = self.grid.cell_position(cell)
            col, row = self.grid.canvas_to_index(x, y)
            self.assertAlmostEqual(col, cell[0])
            self.assertAlmostEqual(row, cell[1])

    def test_cell_count(self):
        self.assertEqual(len(list(self.grid.cells())), 400)

    def test_nearest_index_snaps_to_closest_point(self):
        x, y = self.grid.cell_position((5, 7))
        self.assertEqual(self.grid.nearest_index(x + 3.0, y - 3.0), (5, 7))

    def test_nearest_index_clamps_outside_grid(self):
        self.assertEqual(self.grid.nearest_index(-500, -500), (0, 0))
        self.assertEqual(self.grid.nearest_index(5000, 5000), (19, 19))

    def test_rejects_degenerate_grid(self):
        with self.assertRaises(ValueError):
            Grid(size=1)


class RasterizeTests(unittest.TestCase):
    def setUp(self):
        self.grid = Grid()
        # Centre of the grid, deliberately between grid points.
        self.center = (self.grid.margin + 9.3 * self.grid.spacing, self.grid.margin + 9.6 * self.grid.spacing)

    def test_zero_radius_selects_only_nearest_point_to_centre(self):
        cells = nearest_cells_on_circle(self.grid, Circle(*self.center, 0.0))
        self.assertEqual(cells, {self.grid.nearest_index(*self.center)})

    def test_selected_points_are_near_the_circle(self):
        # Every selected point is the nearest point to some perimeter sample, so it
        # lies within half a cell diagonal of the perimeter.
        radius = 5.0 * self.grid.spacing
        circle = Circle(self.center[0], self.center[1], radius)
        cells = nearest_cells_on_circle(self.grid, circle)
        tolerance = self.grid.spacing * math.sqrt(2.0) / 2.0 + 1e-9
        for cell in cells:
            gap = abs(distance(self.center, self.grid.cell_position(cell)) - radius)
            self.assertLessEqual(gap, tolerance)

    def test_ring_is_not_empty_and_has_no_gaps_for_medium_circle(self):
        radius = 6.0 * self.grid.spacing
        circle = Circle(self.center[0], self.center[1], radius)
        cells = nearest_cells_on_circle(self.grid, circle)
        self.assertGreater(len(cells), 20)
        # No angular direction is left uncovered: for 72 perimeter points, the
        # grid point nearest to each lies within one cell of a selected point.
        for k in range(72):
            angle = 2 * math.pi * k / 72
            nearest = self.grid.nearest_index(*circle.point_at(angle))
            closest_selected = min(
                max(abs(nearest[0] - c), abs(nearest[1] - r)) for c, r in cells
            )
            self.assertLessEqual(closest_selected, 1)

    def test_sample_count_grows_with_radius(self):
        small = sample_count(10.0, self.grid.spacing)
        large = sample_count(300.0, self.grid.spacing)
        self.assertGreater(large, small)
        self.assertGreaterEqual(small, 16)

    def test_bound_radii_enclose_selected_points(self):
        radius = 5.0 * self.grid.spacing
        circle = Circle(self.center[0], self.center[1], radius)
        cells = nearest_cells_on_circle(self.grid, circle)
        inner, outer = bound_radii(self.grid, circle.center, cells)
        self.assertLessEqual(inner, outer)
        for cell in cells:
            d = distance(circle.center, self.grid.cell_position(cell))
            self.assertGreaterEqual(d, inner - 1e-9)
            self.assertLessEqual(d, outer + 1e-9)

    def test_bound_radii_require_cells(self):
        with self.assertRaises(ValueError):
            bound_radii(self.grid, self.center, set())


if __name__ == "__main__":
    unittest.main()
