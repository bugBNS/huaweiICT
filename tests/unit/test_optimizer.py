from __future__ import annotations

from schemas.models import CounterfactualResult, StrategyId, StrategyOutcome
from sim.optimizer.ranker import rank_strategies


def _result(outcomes: list[StrategyOutcome]) -> CounterfactualResult:
    return CounterfactualResult(
        run_id="run_x",
        scenario_id="sc_x",
        model_version="test",
        risk_rule_version="risk-v0.1",
        coordinate_mode="GROUND_METRIC",
        timestamp_ms=0,
        initial_state_id="state_0",
        recommended_strategy=None,
        no_feasible_strategy=False,
        outcomes=outcomes,
        explanation="test",
        simulation_advice=True,
    )


def test_high_risk_is_not_recommended() -> None:
    result = _result(
        [
            StrategyOutcome(strategy_id=StrategyId.KEEP, feasible=True, delay_s=0, scene_risk_index=0.9),
            StrategyOutcome(strategy_id=StrategyId.F_SLOW_50, feasible=True, delay_s=2, scene_risk_index=0.2),
        ]
    )
    ranked = rank_strategies(result, risk_cap=0.45)
    assert ranked.recommended_strategy is StrategyId.F_SLOW_50
    assert ranked.no_feasible_strategy is False


def test_no_feasible_strategy_is_explicit() -> None:
    result = _result(
        [StrategyOutcome(strategy_id=StrategyId.KEEP, feasible=True, delay_s=0, scene_risk_index=0.9)]
    )
    ranked = rank_strategies(result, risk_cap=0.45)
    assert ranked.recommended_strategy is None
    assert ranked.no_feasible_strategy is True
    assert "没有可行策略" in ranked.explanation
