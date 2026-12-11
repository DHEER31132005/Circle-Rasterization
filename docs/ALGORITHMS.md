# Algorithms

This document explains the algorithms behind both problems and why they were chosen.

## 1. Coordinate spaces

The program works in two spaces and converts between them in `grid.py`.

* **Canvas space** is continuous pixel coordinates. Mouse input and circles live here.
  A circle's centre can be any real point.
* **Grid space** is integer index coordinates `(col, row)` from `0` to `19`. Grid point
  `(c, r)` sits at canvas position `margin + (c, r) * spacing`, where
  `spacing = span / (size - 1)`.

Because the centre is never snapped, the circle can fall between grid points, which is
exactly the case the nearest-neighbour rule has to handle.

## 2. Problem 1: rasterizing a circle

### What "nearest" means

A grid point represents a circle when it is the grid point nearest to at least one
point on the circle's perimeter.

Two other definitions were considered and rejected:

* **Radial error threshold** (select points whose distance from the centre is within
  some tolerance of the radius). This needs a hand-picked tolerance, and it can select
  too many points near the ends of a shallow arc or too few for small circles.
* **Only the nearest point to the centre** does not describe a circle at all.

The chosen rule has no tuning parameter that changes the meaning. It answers the
question "which grid points does the circle pass closest to?" directly.

### Sampling

The perimeter is sampled at `n` angles, with `n` chosen so that consecutive samples are
at most half a grid spacing apart:

    n = max(16, ceil(2 * pi * r * 2 / spacing))

Half a spacing matters for correctness. Any grid point that the circle passes near lies
inside the Voronoi cell of some sample's nearest point, so it cannot be skipped. As a
result the selected set is never empty and forms an unbroken ring.

### Finding the nearest grid point

For a sample at canvas position `(x, y)`, the nearest grid point is the one whose
index coordinates are the rounded values of `canvas_to_index(x, y)`, clamped to
`[0, size - 1]`. This is constant time per sample. Clamping handles circles that extend
beyond the grid, where the nearest grid point is on the edge.

Complexity: `O(n)` time and `O(n)` space, where `n` is proportional to the radius.

### Inner and outer circles

The highlighted points are measured from the user's centre. The inner radius is the
distance to the closest highlighted point, and the outer radius is the distance to the
farthest. Both circles are centred on the user's centre, as the specification requires.

## 3. Problem 2: best-fit circle

### Kasa least-squares method

For centred coordinates `(u, v) = (x - mean_x, y - mean_y)`, every point on a circle with
centre `(a, b)` and radius `r` satisfies

    u^2 + v^2 = A u + B v + C,    where A = 2a, B = 2b, C = r^2 - a^2 - b^2.

This is linear in `A`, `B`, `C`. Minimising the squared algebraic error gives the normal
equations, a 3 x 3 linear system solved by Gaussian elimination with partial pivoting.
Then:

    centre = (mean_x + A / 2, mean_y + B / 2)
    radius = sqrt(C + A^2/4 + B^2/4)

**Why this method:** it is exact for points on a circle, needs no iteration or initial
guess, and runs in `O(n)` time. Geometric fits such as Gauss-Newton can refine the result
but are not needed here.

**Degenerate input:** fewer than three points, or collinear points, make the normal
matrix singular, and the function returns `None`. The status line then explains why.

### Centring

Subtracting the centroid before fitting keeps the numbers small and the matrix well
conditioned. The answer is unchanged, because the centroid is shifted back at the end.

## 4. Extra credit: best-fit ellipse

### General conic

Any ellipse, hyperbola, or parabola is a conic:

    A u^2 + B uv + C v^2 + D u + E v + F = 0.

Scaling the equation does not change the curve, so one coefficient can be fixed. Setting
`F = -1` (the constant term, in centred coordinates) makes the remaining coefficients
`(A, B, C, D, E)` the unknowns of a linear least-squares problem. The rows are
`[u^2, uv, v^2, u, v]` and the targets are all `1`.

Fixing `F = -1` assumes the centred origin is not on the conic. For points spread around
a closed curve the centroid is normally inside it, so this holds for typical selections.
When it does not hold, the fit can be poor. The ellipse test rejects some such cases
(the program then reports that no ellipse was found), but a poor ellipse can still be drawn.

### Conversion to geometry

1. **Ellipse test.** The quadratic form `[[A, B/2], [B/2, C]]` is positive definite exactly
   when `4AC - B^2 > 0`. If not, the conic is a hyperbola or a parabola, and the fit is rejected.
2. **Centre.** The gradient vanishes at
   `u0 = (B E - 2 C D) / (4AC - B^2)` and `v0 = (B D - 2 A E) / (4AC - B^2)`.
3. **Shifted constant.** Moving the origin to the centre gives
   `k = 1 - (D u0 + E v0) / 2`, and the curve becomes `x'^T M x' = k`.
4. **Axes.** The eigenvalues of `M` are `lambda = mean +/- spread`, where
   `mean = (A + C) / 2` and `spread = sqrt(((A - C) / 2)^2 + (B / 2)^2)`. Along an
   eigen-direction the boundary lies at distance `sqrt(k / lambda)`. Both eigenvalue
   ratios must be positive for a real ellipse.
5. **Orientation.** The major-axis angle is `phi = 0.5 * atan2(B, A - C)` for the larger
   eigenvalue. The larger semi-axis is labelled the major axis.

The fit is verified in `tests/test_fitting.py` on an axis-aligned ellipse and on a
rotated one, and a hyperbola is confirmed to be rejected.

## 5. Numerical linear algebra

`linalg.py` implements Gaussian elimination with partial pivoting, which chooses the
largest available pivot in each column to limit rounding error. A pivot smaller than
`TOLERANCE` marks the system as singular. The matrices here are at most 5 x 5, so the
simple dense method is both sufficient and easy to check by hand.
