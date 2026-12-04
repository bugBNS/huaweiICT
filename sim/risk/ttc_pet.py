"""TTC / PET / clearance metrics for two ground-metric tracks (B-04)."""

from __future__ import annotations

import math
from dataclasses import dataclass

from schemas.models import RiskMetrics

from .geometry import clearance_at

DEFAULTS = {
    "risk_distance_m": 3.0,
    "ttc_horizon_s": 4.0,
    "clearance_weight": 0.6,
    "ttc_weight": 0.4,
}


@dataclass
class RiskComputation:
    metrics: RiskMetrics
    conflict_index: int | None
    conflict_x: float | None
    conflict_y: float | None
    ttc_s: float | None


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def compute_risk(
    forklift_points: list[dict],
    person_points: list[dict],
    dt_s: float = 0.1,
    params: dict | None = None,
) -> RiskComputation:
    if dt_s <= 0:
        raise ValueError("dt_s must be positive")
    if len(forklift_points) != len(person_points):
        raise ValueError("tracks must have the same length")
    cfg = {**DEFAULTS, **(params or {})}
    if not forklift_points:
        return RiskComputation(
            RiskMetrics(scene_risk_index=0.0), None, None, None, None
        )

    clearances: list[float] = []
    distances: list[float] = []
    for f, p in zip(forklift_points, person_points):
        clearances.append(clearance_at(f, p))
        distances.append(math.hypot(float(p["x"]) - float(f["x"]), float(p["y"]) - float(f["y"])))

    min_index = min(range(len(clearances)), key=clearances.__getitem__)
    min_clearance = max(0.0, clearances[min_index])

    ttc_s: float | None = None
    for i in range(1, len(distances)):
        closing_speed = (distances[i - 1] - distances[i]) / dt_s
        if closing_speed > 0.05:
            candidate = max(0.0, distances[i] / closing_speed)
            if candidate <= cfg["ttc_horizon_s"]:
                ttc_s = candidate if ttc_s is None else min(ttc_s, candidate)

    clearance_risk = _clamp(1.0 - min_clearance / cfg["risk_distance_m"])
    ttc_risk = 0.0 if ttc_s is None else _clamp(1.0 - ttc_s / cfg["ttc_horizon_s"])
    scene_risk = _clamp(
        cfg["clearance_weight"] * clearance_risk + cfg["ttc_weight"] * ttc_risk
    )

    f = forklift_points[min_index]
    p = person_points[min_index]
    return RiskComputation(
        metrics=RiskMetrics(
            ttc_s=None if ttc_s is None else round(ttc_s, 4),
            pet_s=None,  # PET needs a shared conflict point; do not fabricate it.
            min_clearance_m=round(min_clearance, 4),
            scene_risk_index=round(scene_risk, 4),
        ),
        conflict_index=min_index,
        conflict_x=(float(f["x"]) + float(p["x"])) / 2,
        conflict_y=(float(f["y"]) + float(p["y"])) / 2,
        ttc_s=ttc_s,
    )
