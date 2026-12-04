"""Run the same initial state under every candidate strategy (B-05)."""

from __future__ import annotations

from schemas.models import CounterfactualResult, MapScenario, StrategyId, StrategyOutcome

from sim.dynamics.engine import SimResult, SimTrack, path_length, simulate
from sim.risk.risk_field import build_risk_field

from .actions import STRATEGIES


def _time_to_x(track: SimTrack, x_target: float) -> float | None:
    for point in track.points:
        if point["x"] >= x_target:
            return point["timestamp_ms"] / 1000.0
    return None


def _track(result: SimResult, class_name: str) -> SimTrack:
    return next(t for t in result.tracks if t.class_name == class_name)


def run_counterfactuals(
    scenario: MapScenario,
    horizon_s: float = 6.0,
    dt_s: float = 0.1,
    risk_params: dict | None = None,
) -> CounterfactualResult:
    keep = simulate(scenario, StrategyId.KEEP, horizon_s=horizon_s, dt_s=dt_s)
    keep_forklift = _track(keep, "forklift")
    # Delay is measured to a common progress point, not the conflict point:
    # the conflict point is computed by the risk module and may be outside the
    # simulation horizon for a stopped/slowed forklift.
    progress_x = scenario.width_m * 0.35
    keep_arrival = _time_to_x(keep_forklift, progress_x) or horizon_s
    keep_path = path_length(keep_forklift)

    outcomes: list[StrategyOutcome] = []
    for spec in STRATEGIES:
        result = keep if spec.strategy_id is StrategyId.KEEP else simulate(
            scenario, spec.strategy_id, horizon_s=horizon_s, dt_s=dt_s
        )
        risk = build_risk_field(scenario, result, risk_params)
        forklift = _track(result, "forklift")
        arrival = _time_to_x(forklift, progress_x)
        delay = max(0.0, (arrival if arrival is not None else horizon_s) - keep_arrival)
        extra_path = max(0.0, path_length(forklift) - keep_path)
        feasible = result.collision_free
        reason = None if feasible else "轨迹越界或穿过障碍物"
        outcomes.append(
            StrategyOutcome(
                strategy_id=spec.strategy_id,
                feasible=feasible,
                delay_s=round(delay, 3) if feasible else None,
                extra_path_m=round(extra_path, 3) if feasible else None,
                scene_risk_index=risk.metrics.scene_risk_index if feasible else None,
                infeasible_reason=reason,
            )
        )

    return CounterfactualResult(
        run_id=scenario.run_id,
        scenario_id=scenario.scenario_id,
        model_version="kinematics-cv-0.1",
        risk_rule_version="risk-v0.1",
        coordinate_mode="GROUND_METRIC",
        timestamp_ms=0,
        initial_state_id=f"{scenario.scenario_id}:t0",
        recommended_strategy=None,
        no_feasible_strategy=False,
        outcomes=outcomes,
        explanation="候选策略的仿真结果；需要人工复核，不向真实设备发送控制命令。",
        simulation_advice=True,
    )
