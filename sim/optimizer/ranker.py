"""Rank feasible strategies under a hard risk cap (B-06)."""

from __future__ import annotations

from schemas.models import CounterfactualResult, StrategyId

from .objective import risk_first_score

DEFAULT_RISK_CAP = 0.45
DEFAULT_DELAY_WEIGHT = 0.15


def rank_strategies(
    result: CounterfactualResult,
    risk_cap: float = DEFAULT_RISK_CAP,
    delay_weight: float = DEFAULT_DELAY_WEIGHT,
) -> CounterfactualResult:
    if not 0.0 <= risk_cap <= 1.0:
        raise ValueError("risk_cap must be in [0, 1]")
    feasible = [o for o in result.outcomes if o.feasible]
    safe = [o for o in feasible if (o.scene_risk_index or 0.0) <= risk_cap]

    if not safe:
        return result.model_copy(
            update={
                "recommended_strategy": None,
                "no_feasible_strategy": True,
                "explanation": (
                    f"在风险上限 {risk_cap:.2f} 下没有可行策略；"
                    "请人工复核或扩大候选动作，不自动下发控制。"
                ),
            }
        )

    best = min(safe, key=lambda o: risk_first_score(o, delay_weight))
    risk = best.scene_risk_index or 0.0
    delay = best.delay_s or 0.0
    keep = next((o for o in result.outcomes if o.strategy_id is StrategyId.KEEP), None)
    comparison = ""
    if keep is not None and keep.scene_risk_index is not None:
        reduction = max(0.0, keep.scene_risk_index - risk)
        comparison = f"，较 KEEP 风险指数降低 {reduction:.2f}"
    return result.model_copy(
        update={
            "recommended_strategy": best.strategy_id,
            "no_feasible_strategy": False,
            "explanation": (
                f"在风险上限 {risk_cap:.2f} 下推荐 {best.strategy_id.value}："
                f"风险指数 {risk:.2f}，延误 {delay:.1f}s{comparison}。"
                "这是仿真建议，需人工确认，不直接控制真实设备。"
            ),
        }
    )
