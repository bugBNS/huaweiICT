"""Convert a simulated pair of tracks into a ground-metric risk field (B-04)."""

from __future__ import annotations

import math

from schemas.models import MapScenario, RiskCell, RiskField

from sim.dynamics.engine import SimResult, SimTrack

from .ttc_pet import DEFAULTS, compute_risk


def _track_by_class(result: SimResult, class_name: str) -> SimTrack:
    for track in result.tracks:
        if track.class_name == class_name:
            return track
    raise ValueError(f"simulation has no {class_name} track")


def build_risk_field(
    scenario: MapScenario,
    result: SimResult,
    params: dict | None = None,
) -> RiskField:
    cfg = {**DEFAULTS, **(params or {})}
    forklift = _track_by_class(result, "forklift")
    person = _track_by_class(result, "person")
    computation = compute_risk(forklift.points, person.points, result.dt_s, cfg)
    metrics = computation.metrics
    if computation.conflict_index is None or computation.conflict_x is None:
        return RiskField(
            run_id=result.run_id,
            scenario_id=result.scenario_id,
            model_version="kinematics-cv-0.1",
            risk_rule_version="risk-v0.1",
            coordinate_mode="GROUND_METRIC",
            timestamp_ms=0,
            metrics=metrics,
            grid=[],
            param_snapshot={**cfg, "grid_resolution_m": 1.0},
        )

    idx = computation.conflict_index
    t_ms = int(forklift.points[idx]["timestamp_ms"])
    cx, cy = computation.conflict_x, computation.conflict_y
    grid: list[RiskCell] = []
    sigma = max(0.5, cfg["risk_distance_m"] / 2)
    for gx in range(int(cx) - 5, int(cx) + 6):
        for gy in range(int(cy) - 5, int(cy) + 6):
            if not (0 <= gx <= scenario.width_m and 0 <= gy <= scenario.height_m):
                continue
            distance = math.hypot(gx - cx, gy - cy)
            risk = metrics.scene_risk_index * math.exp(-(distance ** 2) / (2 * sigma ** 2))
            risk = round(max(0.0, min(1.0, risk)), 4)
            if risk >= 0.01:
                grid.append(RiskCell(x=float(gx), y=float(gy), t_ms=t_ms, risk=risk))

    return RiskField(
        run_id=result.run_id,
        scenario_id=result.scenario_id,
        model_version="kinematics-cv-0.1",
        risk_rule_version="risk-v0.1",
        coordinate_mode="GROUND_METRIC",
        timestamp_ms=t_ms,
        metrics=metrics,
        grid=grid,
        param_snapshot={
            **cfg,
            "grid_resolution_m": 1.0,
            "conflict_point": [round(cx, 3), round(cy, 3)],
        },
    )
