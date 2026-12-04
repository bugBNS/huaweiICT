"""Simple braking-distance envelope used in the risk explanation (B-04)."""

from __future__ import annotations


def braking_distance_m(speed_mps: float, decel_mps2: float = 1.2, reaction_time_s: float = 0.8) -> float:
    if speed_mps < 0 or decel_mps2 <= 0 or reaction_time_s < 0:
        raise ValueError("speed/reaction must be non-negative and decel positive")
    return speed_mps * reaction_time_s + speed_mps * speed_mps / (2 * decel_mps2)
