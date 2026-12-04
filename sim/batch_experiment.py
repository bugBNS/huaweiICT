"""B-09 small-batch counterfactual experiment (synthetic data, no cloud)."""

from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter
from pathlib import Path

from sim.interventions.runner import run_counterfactuals
from sim.optimizer.ranker import rank_strategies
from sim.scenario.generator import generate_scenarios


def percentile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int(round((len(ordered) - 1) * q))))
    return round(ordered[index], 4)


def run_batch(count: int, horizon_s: float = 6.0, dt_s: float = 0.1) -> dict:
    scenarios = generate_scenarios(count, seed_base=0)
    keep_risks: list[float] = []
    recommended_risks: list[float] = []
    reductions: list[float] = []
    delays: list[float] = []
    strategies: Counter[str] = Counter()
    no_feasible = 0
    for scenario in scenarios:
        ranked = rank_strategies(run_counterfactuals(scenario, horizon_s=horizon_s, dt_s=dt_s))
        keep = next(o for o in ranked.outcomes if o.strategy_id.value == "KEEP")
        if keep.scene_risk_index is None:
            continue
        keep_risks.append(keep.scene_risk_index)
        if ranked.no_feasible_strategy or ranked.recommended_strategy is None:
            no_feasible += 1
            continue
        chosen = next(o for o in ranked.outcomes if o.strategy_id == ranked.recommended_strategy)
        if chosen.scene_risk_index is None:
            continue
        recommended_risks.append(chosen.scene_risk_index)
        reductions.append(max(0.0, keep.scene_risk_index - chosen.scene_risk_index))
        delays.append(chosen.delay_s or 0.0)
        strategies[ranked.recommended_strategy.value] += 1

    def summary(values: list[float]) -> dict:
        return {
            "n": len(values),
            "mean": round(statistics.fmean(values), 4) if values else None,
            "median": round(statistics.median(values), 4) if values else None,
            "p90": percentile(values, 0.9),
            "max": round(max(values), 4) if values else None,
        }

    return {
        "scenario_count": len(scenarios),
        "evaluated": len(keep_risks),
        "no_feasible_count": no_feasible,
        "keep_risk": summary(keep_risks),
        "recommended_risk": summary(recommended_risks),
        "risk_reduction": summary(reductions),
        "delay_s": summary(delays),
        "recommended_strategy_counts": dict(strategies),
        "note": f"Synthetic {len(scenarios)}-scene batch; not real accident statistics.",
        "config": {"horizon_s": horizon_s, "dt_s": dt_s, "risk_cap": 0.45},
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--out", default="reports/e2e-experiment.json")
    args = parser.parse_args()
    result = run_batch(args.count)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2)[:2000])


if __name__ == "__main__":
    main()
