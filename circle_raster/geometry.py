"""Immutable geometry types and helpers. Pure Python with no GUI dependencies."""

import math
from dataclasses import dataclass
from typing import List, Tuple

Point = Tuple[float, float]


def distance(p: Point, q: Point) -> float:
    """Euclidean distance between two points."""
    return math.hypot(q[0] - p[0], q[1] - p[1])


@dataclass(frozen=True)
class Circle:
    """A circle given by its centre and radius."""

    cx: float
    cy: float
    radius: float

    @property
    def center(self) -> Point:
        return (self.cx, self.cy)

    def point_at(self, angle: float) -> Point:
        """Point on the circumference at the given angle in radians."""
        return (
            self.cx + self.radius * math.cos(angle),
            self.cy + self.radius * math.sin(angle),
        )


@dataclass(frozen=True)
class Ellipse:
    """An ellipse given by its centre, semi-axes, and the direction of the major axis."""

    cx: float
    cy: float
    semi_major: float
    semi_minor: float
    angle: float  # radians, measured from the x axis to the major axis

    @property
    def center(self) -> Point:
        return (self.cx, self.cy)

    def point_at(self, t: float) -> Point:
        """Point on the outline at parameter t in radians."""
        local_x = self.semi_major * math.cos(t)
        local_y = self.semi_minor * math.sin(t)
        cos_a = math.cos(self.angle)
        sin_a = math.sin(self.angle)
        return (
            self.cx + local_x * cos_a - local_y * sin_a,
            self.cy + local_x * sin_a + local_y * cos_a,
        )

    def outline(self, segments: int) -> List[Point]:
        """Closed polyline approximating the outline, with segments + 1 points."""
        return [self.point_at(2.0 * math.pi * k / segments) for k in range(segments + 1)]
