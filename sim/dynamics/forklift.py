"""Simplified forklift kinematics (B-03)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ForkliftLimits:
    max_speed_mps: float = 2.5
    max_accel_mps2: float = 0.8
    max_decel_mps2: float = 1.2
    max_yaw_rate_rad_s: float = 0.8


def approach(current: float, target: float, max_delta: float) -> float:
    if target > current:
        return min(target, current + max_delta)
    return max(target, current - max_delta)
