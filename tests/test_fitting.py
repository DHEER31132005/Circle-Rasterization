"""Tests for the linear solver and the circle and ellipse fitting routines."""

import math
import unittest

from circle_raster.fitting import fit_circle, fit_ellipse
from circle_raster.geometry import Circle, Ellipse
from circle_raster.linalg import least_squares, solve


def _circle_points(circle, count):
    return [circle.point_at(2.0 * math.pi * k / count) for k in range(count)]


def _ellipse_points(ellipse, count):
    return [ellipse.point_at(2.0 * math.pi * k / count) for k in range(count)]


class SolverTests(unittest.TestCase):
    def test_solves_small_system(self):
        solution = solve([[2.0, 1.0], [1.0, 3.0]], [5.0, 10.0])
        self.assertAlmostEqual(solution[0], 1.0)
        self.assertAlmostEqual(solution[1], 3.0)

    def test_singular_system_returns_none(self):
        self.assertIsNone(solve([[1.0, 2.0], [2.0, 4.0]], [1.0, 2.0]))

    def test_least_squares_recovers_exact_line(self):
        rows = [[x, 1.0] for x in range(5)]
        targets = [2.0 * x + 3.0 for x in range(5)]
        slope, intercept = least_squares(rows, targets)
        self.assertAlmostEqual(slope, 2.0)
        self.assertAlmostEqual(intercept, 3.0)


class CircleFitTests(unittest.TestCase):
    def test_recovers_exact_circle(self):
        truth = Circle(7.5, -2.25, 4.0)
        fitted = fit_circle(_circle_points(truth, 24))
        self.assertIsNotNone(fitted)
        self.assertAlmostEqual(fitted.cx, truth.cx, places=6)
        self.assertAlmostEqual(fitted.cy, truth.cy, places=6)
        self.assertAlmostEqual(fitted.radius, truth.radius, places=6)

    def test_fits_points_on_arc(self):
        truth = Circle(0.0, 0.0, 10.0)
        arc = [truth.point_at(a) for a in (0.1, 0.5, 0.9, 1.4, 2.0)]
        fitted = fit_circle(arc)
        self.assertAlmostEqual(fitted.radius, 10.0, places=6)

    def test_too_few_points(self):
        self.assertIsNone(fit_circle([(0.0, 0.0), (1.0, 1.0)]))

    def test_collinear_points_have_no_circle(self):
        self.assertIsNone(fit_circle([(0.0, 0.0), (1.0, 1.0), (2.0, 2.0), (3.0, 3.0)]))


class EllipseFitTests(unittest.TestCase):
    def test_recovers_axis_aligned_ellipse(self):
        truth = Ellipse(1.0, -1.0, 4.0, 2.0, 0.0)
        fitted = fit_ellipse(_ellipse_points(truth, 36))
        self.assertIsNotNone(fitted)
        self.assertAlmostEqual(fitted.cx, 1.0, places=6)
        self.assertAlmostEqual(fitted.cy, -1.0, places=6)
        self.assertAlmostEqual(fitted.semi_major, 4.0, places=6)
        self.assertAlmostEqual(fitted.semi_minor, 2.0, places=6)

    def test_recovers_rotated_ellipse(self):
        angle = math.radians(30)
        truth = Ellipse(0.0, 0.0, 3.0, 1.0, angle)
        fitted = fit_ellipse(_ellipse_points(truth, 48))
        self.assertIsNotNone(fitted)
        self.assertAlmostEqual(fitted.semi_major, 3.0, places=6)
        self.assertAlmostEqual(fitted.semi_minor, 1.0, places=6)
        # The major axis direction is defined modulo pi.
        difference = (fitted.angle - angle) % math.pi
        self.assertLess(min(difference, math.pi - difference), 1e-6)

    def test_too_few_points(self):
        self.assertIsNone(fit_ellipse([(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0)]))

    def test_hyperbola_is_rejected(self):
        # Points on x*y = 1 lie on a hyperbola, not an ellipse.
        points = [(t, 1.0 / t) for t in (0.5, 1.0, 1.5, 2.0, 3.0, -0.5, -1.0, -2.0)]
        self.assertIsNone(fit_ellipse(points))


if __name__ == "__main__":
    unittest.main()
