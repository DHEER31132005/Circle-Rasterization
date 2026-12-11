# Circle Rasterization and Best-Fit Circle

Two interactive tools on a 20 x 20 grid of points, written in Python.

* **Problem 1:** draw a circle by dragging, then see which grid points represent it.
* **Problem 2:** select grid points and see the best-fit circle through them.
  Extra credit: the best-fit ellipse (press `E`).

## Requirements

* Python 3.8 or newer.
* Tkinter, which comes with the standard Python installer for Windows and macOS.
  On Debian or Ubuntu Linux, install it with `sudo apt install python3-tk`.

No third-party packages are used. All algorithms are original and written with the
standard library only.

## Running

Windows (Command Prompt or PowerShell):

    py main.py 1
    py main.py 2

macOS or Linux:

    python3 main.py 1
    python3 main.py 2

Running `main.py` with no argument starts Problem 1.

## Controls

**Problem 1**

| Action | Result |
| --- | --- |
| Press and drag | Sets the centre at the press point and the radius to the mouse distance. A dashed preview follows the mouse. |
| Release | Erases the preview, highlights the nearest grid points in blue, and draws the user circle (thick blue) and the inner and outer bounds (thin red). |
| Press and drag again | Resets the grid to gray and starts a new circle. |

**Problem 2**

| Key or action | Result |
| --- | --- |
| Click a grid point | Toggles it between gray and blue. Clicks between points are ignored. |
| `G` | Draws the least-squares best-fit circle through the selected points. |
| `E` | Extra credit: draws the least-squares best-fit ellipse. |
| `C` | Clears the selection and the fitted curve. |

The status line at the bottom of each window reports the result and any problem,
such as too few points.

## Project layout

    circle_rasterization_project/
    ├── main.py                    entry point: python main.py [1|2]
    ├── circle_raster/
    │   ├── config.py              all tunable constants (sizes, colors, pen widths)
    │   ├── geometry.py            Circle and Ellipse types, distance helper
    │   ├── grid.py                grid model; maps canvas space <-> grid index space
    │   ├── rasterize.py           Problem 1 nearest-neighbour rasterization and bounds
    │   ├── linalg.py              Gaussian elimination and least squares
    │   ├── fitting.py             Problem 2 circle (Kasa) and ellipse fits
    │   ├── window.py              shared Tk window: grid drawing and helpers
    │   ├── problem1.py            Problem 1 application
    │   └── problem2.py            Problem 2 application
    ├── tests/
    │   ├── test_rasterize.py      grid mapping and rasterization tests
    │   └── test_fitting.py        solver, circle fit and ellipse fit tests
    └── docs/
        └── ALGORITHMS.md          explanation of every algorithm

The design keeps the logic separate from the interface. Geometry, grid, rasterization,
and fitting modules do not import tkinter, so they can be tested without a display.

## Running the tests

From the project folder:

    python -m unittest discover -s tests -v

All 23 tests should pass. They cover grid coordinate mapping, nearest-neighbour
rasterization guarantees, exact recovery of circles and ellipses from synthetic
points, rejection of degenerate input (collinear points, too few points, and a
hyperbola), and the linear solver.

## Design notes

* **Canvas space and grid space are separate.** Mouse input and circle geometry are in
  pixels, and a circle's centre is never snapped to a grid point. The grid model converts
  between the two spaces.
* **What "nearest" means.** A grid point represents a circle when it is the nearest grid
  point to some point on the circle's perimeter. See `docs/ALGORITHMS.md` for the reasoning.
* **No global mutable state.** Each window owns its grid and its items, and constants live
  in `config.py`.

For the full explanation of each algorithm, see `docs/ALGORITHMS.md`.
