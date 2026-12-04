from __future__ import annotations

from sim.interventions.runner import run_counterfactuals
from sim.optimizer.ranker import rank_strategies
from sim.scenario.generator import generate_scenario
from schemas.models import StrategyId


def test_six_strategies_are_comparable() -> None:
    scenario = generate_scenario(42, split="demo")
    result = rank_strategies(run_counterfactuals(scenario))
    assert len(result.outcomes) == 6
    assert {o.strategy_id for o in result.outcomes} == set(StrategyId)
    assert result.simulation_advice is True
    assert result.recommended_strategy is not None
    assert result.no_feasible_strategy is False
    assert "仿真建议" in result.explanation
