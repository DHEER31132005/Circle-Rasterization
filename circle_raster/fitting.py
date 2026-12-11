"""Least-squares circle and ellipse fitting. Pure Python.

Both fits are computed in grid index coordinates, so the numbers stay small and
well conditioned. Points are first centred on their centroid, which improves
numerical stability without changing the answer.

Circle fit (Kasa method)
    For a circle with centre (a, b) and radius r, every point satisfies
        u^2 + v^2 = 2a u + 2b v + (r^2 - a^2 - b^2)
    where (u, v) are centred coordinates. This is linear in the unknowns
    A = 2a, B = 2b and C = r^2 - a^2 - b^2, so least squares gives the answer
    directly.

Ellipse fit (general conic with normalisation)
    A general conic is A u^2 + B uv + C v^2 + D u + E v + F = 0. Fixing F = -1
    removes the scale freedom, so the conic becomes linear in (A, B, C, D, E).
    The fitted conic is then converted to centre, semi-axes, and angle by
    completing the square and finding the eigen-directions of the quadratic form.
"""

import math
from typing import List, Optional, Sequence

from . import config
from .geometry import Circle, Ellipse, Point
from .linalg import least_squares


def _centroid(points: Sequence[Point]) -> Point:
    count = len(points)
    return (sum(x for x, _ in points) / count, sum(y for _, y in points) / count)


def fit_circle(points: Sequence[Point]) -> Optional[Circle]:
    """Least-squares circle through the points, or None if the fit is not defined.

    Needs at least three points that are not collinear.
    """
    if len(points) < 3:
        return None
    mx, my = _centroid(points)

    rows: List[List[float]] = []
    targets: List[float] = []
    for x, y in points:
        u = x - mx
        v = y - my
        rows.append([u, v, 1.0])
        targets.append(u * u + v * v)

    solution = least_squares(rows, targets)
    if solution is None:
        return None
    a, b, c = solution
    centre_u = a / 2.0
    centre_v = b / 2.0
    radius_squared = c + centre_u * centre_u + centre_v * centre_v
    if radius_squared <= 0.0:
        return None
    return Circle(mx + centre_u, my + centre_v, math.sqrt(radius_squared))


def fit_ellipse(points: Sequence[Point]) -> Optional[Ellipse]:
    """Least-squares ellipse through the points, or None if no ellipse fits.

    Needs at least five points. Returns None when the best conic is a hyperbola
    or a parabola, which is not an ellipse.
    """
    if len(points) < 5:
        return None
    mx, my = _centroid(points)

    rows: List[List[float]] = []
    for x, y in points:
        u = x - mx
        v = y - my
        rows.append([u * u, u * v, v * v, u, v])
    targets = [1.0] * len(points)

    solution = least_squares(rows, targets)
    if solution is None:
        return None
    coef_a, coef_b, coef_c, coef_d, coef_e = solution

    # The conic is a quadratic form plus a linear term. The determinant of the
    # quadratic-form matrix is positive only for an ellipse.
    determinant = 4.0 * coef_a * coef_c - coef_b * coef_b
    if determinant <= config.TOLERANCE:
        return None

    # Centre of the conic, where the gradient vanishes.
    centre_u = (coef_b * coef_e - 2.0 * coef_c * coef_d) / determinant
    centre_v = (coef_b * coef_d - 2.0 * coef_a * coef_e) / determinant

    # Value of the conic at its centre, moved to the centre as a constant term.
    k = 1.0 - 0.5 * (coef_d * centre_u + coef_e * centre_v)

    # Eigenvalues of the quadratic-form matrix [[A, B/2], [B/2, C]].
    mean = 0.5 * (coef_a + coef_c)
    spread = math.hypot(0.5 * (coef_a - coef_c), 0.5 * coef_b)
    lambda_major = mean + spread
    lambda_minor = mean - spread

    # Along an eigen-direction with eigenvalue lam, the boundary is at distance sqrt(k / lam).
    # Both ratios must be positive for the boundary to be real.
    if k / lambda_major <= 0.0 or k / lambda_minor <= 0.0:
        return None

    angle_first = 0.5 * math.atan2(coef_b, coef_a - coef_c)
    semi_first = math.sqrt(k / lambda_major)
    semi_second = math.sqrt(k / lambda_minor)

    if semi_first >= semi_second:
        semi_major, semi_minor, angle = semi_first, semi_second, angle_first
    else:
        semi_major, semi_minor, angle = semi_second, semi_first, angle_first + math.pi / 2.0

    return Ellipse(mx + centre_u, my + centre_v, semi_major, semi_minor, angle)
