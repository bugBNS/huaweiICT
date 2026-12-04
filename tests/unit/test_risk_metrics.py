from __future__ import annotations

from sim.dynamics.engine import simulate
from sim.risk.geometry import circle_rect_clearance
from sim.risk.risk_field import build_risk_field
from sim.risk.ttc_pet import compute_risk
from sim.scenario.generator import generate_scenario


def test_clearance_sign() -> None:
    # Person centered on the forklift footprint => negative clearance.
    assert circle_rect_clearance(0.0, 0.0, 0.0, 0.0, 0.0) < 0
    # Far away => positive clearance.
    assert circle_rect_clearance(10.0, 10.0, 0.0, 0.0, 0.0) > 0


def test_no_conflict_returns_null_ttc() -> None:
    forklift = [{"x": 0.0, "y": 0.0, "heading_rad": 0.0, "timestamp_ms": i * 100} for i in range(10)]
    person = [{"x": 10.0, "y": 10.0, "timestamp_ms": i * 100} for i in range(10)]
    result = compute_risk(forklift, person, dt_s=0.1)
    assert result.metrics.ttc_s is None
    assert result.metrics.min_clearance_m is not None
    assert result.metrics.min_clearance_m >= 0


def test_risk_field_has_metric_grid() -> None:
    scenario = generate_scenario(42, split="demo")
    sim = simulate(scenario, "KEEP")
    field = build_risk_field(scenario, sim)
    assert field.coordinate_mode.value == "GROUND_METRIC"
    assert field.risk_rule_version == "risk-v0.1"
    assert 0.0 <= field.metrics.scene_risk_index <= 1.0
    assert field.grid
    assert all(0.0 <= cell.risk <= 1.0 for cell in field.grid)
