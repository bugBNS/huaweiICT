"""Geometric clearance for a forklift rectangle and a pedestrian circle (B-04)."""

from __future__ import annotations

import math

FORKLIFT_LENGTH_M = 2.2
FORKLIFT_WIDTH_M = 1.2
PERSON_RADIUS_M = 0.35


def circle_rect_clearance(
    px: float,
    py: float,
    fx: float,
    fy: float,
    heading_rad: float,
    length_m: float = FORKLIFT_LENGTH_M,
    width_m: float = FORKLIFT_WIDTH_M,
    radius_m: float = PERSON_RADIUS_M,
) -> float:
    """Signed clearance; negative means the circle overlaps the rectangle."""
    dx, dy = px - fx, py - fy
    c, s = math.cos(-heading_rad), math.sin(-heading_rad)
    local_x = c * dx - s * dy
    local_y = s * dx + c * dy
    nearest_x = max(-length_m / 2, min(length_m / 2, local_x))
    nearest_y = max(-width_m / 2, min(width_m / 2, local_y))
    distance = math.hypot(local_x - nearest_x, local_y - nearest_y)
    return distance - radius_m


def clearance_at(forklift_point: dict, person_point: dict) -> float:
    return circle_rect_clearance(
        float(person_point["x"]),
        float(person_point["y"]),
        float(forklift_point["x"]),
        float(forklift_point["y"]),
        float(forklift_point.get("heading_rad", 0.0)),
    )
