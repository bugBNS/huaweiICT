"""Deterministic 2D kinematics used by risk and counterfactual modules (B-03)."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from schemas.models import MapScenario, StrategyId

from .forklift import ForkliftLimits, approach
from .pedestrian import PedestrianLimits

FORKLIFT_LIMITS = ForkliftLimits()
PEDESTRIAN_LIMITS = PedestrianLimits()


@dataclass
class AgentState:
    agent_id: str
    class_name: str
    x: float
    y: float
    heading_rad: float
    speed_mps: float
    goal_x: float
    goal_y: float
    reaction_time_s: float


@dataclass
class SimTrack:
    agent_id: str
    class_name: str
    points: list[dict] = field(default_factory=list)


@dataclass
class SimResult:
    run_id: str
    scenario_id: str
    strategy: StrategyId
    dt_s: float
    horizon_s: float
    tracks: list[SimTrack]
    collision_free: bool = True


def _inside_polygon(x: float, y: float, vertices: list[tuple[float, float]]) -> bool:
    inside = False
    j = len(vertices) - 1
    for i, (xi, yi) in enumerate(vertices):
        xj, yj = vertices[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def _wrap(angle: float) -> float:
    while angle > math.pi:
        angle -= 2 * math.pi
    while angle < -math.pi:
        angle += 2 * math.pi
    return angle


def _goal_for_strategy(agent, strategy: StrategyId, width: float, height: float) -> tuple[float, float]:
    goal_x, goal_y = agent.goal
    if strategy is StrategyId.DETOUR and agent.class_name == "forklift":
        # Move the forklift to the adjacent open lane.  Both candidate lanes are
        # inside the open y=5..15 aisle for the default map.
        detour_y = goal_y + 1.5 if goal_y + 1.5 <= height - 1.0 else goal_y - 1.5
        return goal_x, max(5.5, min(height - 1.0, detour_y))
    return goal_x, goal_y


def simulate(
    scenario: MapScenario,
    strategy: StrategyId | str = StrategyId.KEEP,
    horizon_s: float = 6.0,
    dt_s: float = 0.1,
) -> SimResult:
    """Simulate every agent from the same initial state under one strategy."""
    strategy = StrategyId(strategy)
    if dt_s <= 0 or horizon_s <= 0:
        raise ValueError("dt_s and horizon_s must be positive")
    steps = int(round(horizon_s / dt_s)) + 1
    states: list[AgentState] = []
    tracks: list[SimTrack] = []
    for agent in scenario.agents:
        goal_x, goal_y = _goal_for_strategy(agent, strategy, scenario.width_m, scenario.height_m)
        dx, dy = goal_x - agent.start[0], goal_y - agent.start[1]
        states.append(
            AgentState(
                agent_id=agent.agent_id,
                class_name=agent.class_name.value,
                x=agent.start[0],
                y=agent.start[1],
                heading_rad=math.atan2(dy, dx),
                speed_mps=agent.speed_mps,
                goal_x=goal_x,
                goal_y=goal_y,
                reaction_time_s=agent.reaction_time_s,
            )
        )
        tracks.append(SimTrack(agent.agent_id, agent.class_name.value))

    collision_free = True
    obstacles = [ob.vertices for ob in scenario.obstacles]
    for step in range(steps):
        t_s = step * dt_s
        for state, track in zip(states, tracks):
            track.points.append(
                {
                    "timestamp_ms": int(round(t_s * 1000)),
                    "x": round(state.x, 4),
                    "y": round(state.y, 4),
                    "speed_mps": round(state.speed_mps, 4),
                    "heading_rad": round(state.heading_rad, 4),
                    "position_unit": "m",
                    "observed": True,
                }
            )
            if step == steps - 1:
                continue

            dx = state.goal_x - state.x
            dy = state.goal_y - state.y
            distance = math.hypot(dx, dy)
            target_speed = _target_speed_for_state(state, scenario, strategy, t_s)
            if distance < 0.25:
                target_speed = 0.0

            desired_heading = math.atan2(dy, dx) if distance > 1e-6 else state.heading_rad
            limits = FORKLIFT_LIMITS if state.class_name == "forklift" else PEDESTRIAN_LIMITS
            turn = max(-limits.max_yaw_rate_rad_s * dt_s,
                       min(limits.max_yaw_rate_rad_s * dt_s, _wrap(desired_heading - state.heading_rad)))
            state.heading_rad += turn

            accelerating = target_speed >= state.speed_mps
            max_delta = (limits.max_accel_mps2 if accelerating else limits.max_decel_mps2) * dt_s
            state.speed_mps = max(0.0, approach(state.speed_mps, target_speed, max_delta))

            state.x += math.cos(state.heading_rad) * state.speed_mps * dt_s
            state.y += math.sin(state.heading_rad) * state.speed_mps * dt_s

            if not (0.0 <= state.x <= scenario.width_m and 0.0 <= state.y <= scenario.height_m):
                collision_free = False
            for poly in obstacles:
                if _inside_polygon(state.x, state.y, list(poly)):
                    collision_free = False

    return SimResult(
        run_id=scenario.run_id,
        scenario_id=scenario.scenario_id or scenario.name,
        strategy=strategy,
        dt_s=dt_s,
        horizon_s=horizon_s,
        tracks=tracks,
        collision_free=collision_free,
    )


def _target_speed_for_state(state: AgentState, scenario: MapScenario, strategy: StrategyId, t_s: float) -> float:
    """Read the base speed from the matching spawn while keeping state compact."""
    base = next(a.speed_mps for a in scenario.agents if a.agent_id == state.agent_id)
    if state.class_name == "forklift":
        if strategy is StrategyId.F_SLOW_75:
            return base * 0.75
        if strategy is StrategyId.F_SLOW_50:
            return base * 0.5
        if strategy is StrategyId.F_STOP:
            return 0.0
        return base
    if strategy is StrategyId.P_YIELD:
        return 0.0 if t_s < state.reaction_time_s + 1.0 else base
    return base


def path_length(track: SimTrack) -> float:
    points = track.points
    return sum(
        math.hypot(b["x"] - a["x"], b["y"] - a["y"])
        for a, b in zip(points, points[1:])
    )


def end_time_s(track: SimTrack) -> float:
    return track.points[-1]["timestamp_ms"] / 1000.0 if track.points else 0.0
