"""Launch the Problem 1 or Problem 2 application.

Usage
    python main.py 1      rasterized circle selection (default)
    python main.py 2      best-fit circle and ellipse through selected points
"""

import argparse
import sys
from typing import List, Optional

from circle_raster.problem1 import CircleRasterizerApp
from circle_raster.problem2 import BestFitApp


def parse_arguments(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Circle rasterization and best-fit tools.")
    parser.add_argument(
        "problem",
        nargs="?",
        choices=["1", "2"],
        default="1",
        help="which problem to run: 1 (rasterized circle) or 2 (best-fit circle)",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    arguments = parse_arguments(argv)
    application = CircleRasterizerApp() if arguments.problem == "1" else BestFitApp()
    application.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
