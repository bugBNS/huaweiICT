"""B-02 deterministic warehouse scenario generator.

The map is a 30 m x 20 m warehouse with four shelf blocks.  Forklifts use the
horizontal main aisle; people cross the vertical aisle.  The generator is
intentionally small and deterministic: the same seed must produce the same
JSON, which is what the training/risk pipeline and tests rely on.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from schemas.models import AgentSpawn, MapScenario, Polygon2D

MAP_WIDTH_M = 30.0
MAP_HEIGHT_M = 20.0
SHELVES = [
    ((2.0, 2.0), (12.0, 2.0), (12.0, 5.0), (2.0, 5.0)),
    ((18.0, 2.0), (28.0, 2.0), (28.0, 5.0), (18.0, 5.0)),
    ((2.0, 15.0), (12.0, 15.0), (12.0, 18.0), (2.0, 18.0)),
    ((18.0, 15.0), (28.0, 15.0), (28.0, 18.0), (18.0, 18.0)),
]


def _shelf(name: str, vertices: tuple[tuple[float, float], ...]) -> Polygon2D:
    return Polygon2D(name=name, kind="shelf", vertices=list(vertices))


def _inside_polygon(x: float, y: float, vertices: list[tuple[float, float]]) -> bool:
    inside = False
    j = len(vertices) - 1
    for i, (xi, yi) in enumerate(vertices):
        xj, yj = vertices[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def _safe(x: float, y: float) -> bool:
    return (
        0.5 <= x <= MAP_WIDTH_M - 0.5
        and 0.5 <= y <= MAP_HEIGHT_M - 0.5
        and not any(_inside_polygon(x, y, list(poly)) for poly in SHELVES)
    )


def generate_scenario(seed: int, split: str = "train") -> MapScenario:
    """Generate one deterministic crossing scenario.

    `split` is one of train/val/test/demo; the caller is responsible for keeping
    the same seed out of different splits when building a real dataset.
    """
    if split not in {"train", "val", "test", "demo"}:
        raise ValueError("split must be train/val/test/demo")
    rng = random.Random(seed)

    forklift_y = rng.choice([9.0, 10.0, 11.0])
    person_x = rng.choice([14.0, 15.0, 16.0])
    forklift_speed = round(rng.uniform(1.5, 2.2), 2)
    person_speed = round(rng.uniform(1.0, 1.5), 2)
    forklift_start = (2.5, forklift_y)
    forklift_goal = (27.5, forklift_y)
    person_start = (person_x, 3.5)
    person_goal = (person_x, 16.5)

    # The chosen aisle coordinates are open by construction; assert so a future
    # map edit does not silently generate agents inside a shelf.
    for point in (forklift_start, forklift_goal, person_start, person_goal):
        if not _safe(*point):
            raise ValueError(f"generated point {point} is outside the safe aisles")

    scenario_id = f"sc_{seed:04d}"
    return MapScenario(
        run_id=f"run_{seed:04d}",
        scenario_id=scenario_id,
        model_version=None,
        risk_rule_version="risk-v0.1",
        coordinate_mode="GROUND_METRIC",
        timestamp_ms=0,
        name=f"aisle_cross_{seed:04d}",
        seed=seed,
        split=split,
        width_m=MAP_WIDTH_M,
        height_m=MAP_HEIGHT_M,
        obstacles=[_shelf(f"shelf_{i}", poly) for i, poly in enumerate(SHELVES, start=1)],
        wait_lines=[
            Polygon2D(
                name="wait_north",
                kind="wait_line",
                vertices=[(person_x - 0.6, 8.5), (person_x + 0.6, 8.5),
                          (person_x + 0.6, 11.5), (person_x - 0.6, 11.5)],
            )
        ],
        agents=[
            AgentSpawn(
                **{"class": "person"},
                agent_id="p1",
                start=person_start,
                goal=person_goal,
                speed_mps=person_speed,
                reaction_time_s=round(rng.uniform(0.3, 0.8), 2),
                script="cross_aisle",
            ),
            AgentSpawn(
                **{"class": "forklift"},
                agent_id="f1",
                start=forklift_start,
                goal=forklift_goal,
                speed_mps=forklift_speed,
                reaction_time_s=round(rng.uniform(0.6, 1.2), 2),
                script="main_aisle",
            ),
        ],
    )


def generate_scenarios(count: int, seed_base: int = 0) -> list[MapScenario]:
    if count < 1:
        raise ValueError("count must be >= 1")
    scenarios: list[MapScenario] = []
    for i in range(count):
        # 70/15/15 split by index; same seed never reused.
        if i % 10 < 7:
            split = "train"
        elif i % 10 < 9:
            split = "val"
        else:
            split = "test"
        scenarios.append(generate_scenario(seed_base + i, split=split))
    return scenarios


def write_scenarios(count: int, out_dir: str | Path, seed_base: int = 0) -> list[Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for scenario in generate_scenarios(count, seed_base=seed_base):
        path = out / f"{scenario.scenario_id}.json"
        path.write_text(
            json.dumps(scenario.model_dump(by_alias=True, mode="json"),
                       ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        paths.append(path)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description="生成可复现的仓库交互场景")
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--seed-base", type=int, default=0)
    parser.add_argument("--out", default="data/scenarios")
    args = parser.parse_args()
    paths = write_scenarios(args.count, args.out, seed_base=args.seed_base)
    print(f"wrote {len(paths)} scenarios -> {args.out}")


if __name__ == "__main__":
    main()
