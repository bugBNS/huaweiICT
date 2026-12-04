"""Simplified pedestrian kinematics (B-03)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PedestrianLimits:
    max_speed_mps: float = 1.8
    max_accel_mps2: float = 1.5
    max_decel_mps2: float = 2.0
    max_yaw_rate_rad_s: float = 2.5
