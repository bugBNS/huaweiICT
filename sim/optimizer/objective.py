"""Risk-first objective for counterfactual ranking (B-06)."""

from __future__ import annotations

from schemas.models import StrategyOutcome


def risk_first_score(outcome: StrategyOutcome, delay_weight: float = 0.15) -> float:
    if not outcome.feasible or outcome.scene_risk_index is None:
        return float("inf")
    delay = outcome.delay_s or 0.0
    return outcome.scene_risk_index + delay_weight * delay
