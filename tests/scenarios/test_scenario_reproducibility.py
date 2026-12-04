from __future__ import annotations

from sim.scenario.generator import generate_scenario, generate_scenarios
from schemas.models import MapScenario


def test_same_seed_same_scenario() -> None:
    a = generate_scenario(42, split="demo")
    b = generate_scenario(42, split="demo")
    assert a.model_dump(by_alias=True) == b.model_dump(by_alias=True)


def test_generated_scenarios_validate_as_map_scenario() -> None:
    scenarios = generate_scenarios(20, seed_base=100)
    assert len(scenarios) == 20
    for scenario in scenarios:
        assert isinstance(scenario, MapScenario)
        assert scenario.coordinate_mode.value == "GROUND_METRIC"
        assert scenario.width_m == 30.0
        assert scenario.height_m == 20.0
        assert {a.class_name.value for a in scenario.agents} == {"person", "forklift"}


def test_agents_start_in_safe_aisles() -> None:
    scenario = generate_scenario(7, split="train")
    for agent in scenario.agents:
        for x, y in (agent.start, agent.goal):
            assert 0.0 < x < scenario.width_m
            assert 0.0 < y < scenario.height_m
            for obstacle in scenario.obstacles:
                # Point-in-polygon; generated points must not be inside shelves.
                inside = False
                vertices = obstacle.vertices
                j = len(vertices) - 1
                for i, (xi, yi) in enumerate(vertices):
                    xj, yj = vertices[j]
                    if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                        inside = not inside
                    j = i
                assert not inside
