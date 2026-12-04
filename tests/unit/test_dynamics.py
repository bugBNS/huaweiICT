from __future__ import annotations

from sim.dynamics.engine import end_time_s, path_length, simulate
from sim.scenario.generator import generate_scenario
from schemas.models import StrategyId


def test_simulation_is_deterministic() -> None:
    scenario = generate_scenario(3, split="demo")
    a = simulate(scenario, StrategyId.KEEP)
    b = simulate(scenario, StrategyId.KEEP)
    assert a.tracks[0].points == b.tracks[0].points
    assert a.tracks[1].points == b.tracks[1].points


def test_stop_strategy_decelerates() -> None:
    scenario = generate_scenario(4, split="demo")
    result = simulate(scenario, StrategyId.F_STOP)
    forklift = next(t for t in result.tracks if t.class_name == "forklift")
    first = forklift.points[0]["speed_mps"]
    last = forklift.points[-1]["speed_mps"]
    assert last <= first
    assert last == 0.0


def test_tracks_stay_in_map_and_path_is_finite() -> None:
    scenario = generate_scenario(5, split="demo")
    result = simulate(scenario, StrategyId.KEEP)
    for track in result.tracks:
        for point in track.points:
            assert 0.0 <= point["x"] <= scenario.width_m
            assert 0.0 <= point["y"] <= scenario.height_m
        assert path_length(track) > 0
        assert end_time_s(track) > 0
