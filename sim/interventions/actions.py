"""Counterfactual strategy catalog (B-05)."""

from __future__ import annotations

from dataclasses import dataclass

from schemas.models import StrategyId


@dataclass(frozen=True)
class StrategySpec:
    strategy_id: StrategyId
    label: str
    description: str
    actor: str


STRATEGIES: tuple[StrategySpec, ...] = (
    StrategySpec(StrategyId.KEEP, "保持", "保持当前速度", "forklift"),
    StrategySpec(StrategyId.F_SLOW_75, "减速到 75%", "叉车目标速度降为当前 75%", "forklift"),
    StrategySpec(StrategyId.F_SLOW_50, "减速到 50%", "叉车目标速度降为当前 50%", "forklift"),
    StrategySpec(StrategyId.F_STOP, "停车", "叉车在制动约束内停车", "forklift"),
    StrategySpec(StrategyId.P_YIELD, "行人等待", "行人观察 1 秒后继续", "person"),
    StrategySpec(StrategyId.DETOUR, "叉车绕行", "叉车换到相邻通道", "forklift"),
)

STRATEGY_BY_ID = {spec.strategy_id: spec for spec in STRATEGIES}


def get_strategy(strategy_id: StrategyId | str) -> StrategySpec:
    return STRATEGY_BY_ID[StrategyId(strategy_id)]
