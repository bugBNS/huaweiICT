"""Build one deterministic demo run from B-02/B-03/B-04/B-05/B-06."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ml.predictor.baselines import TrackSeries, build_bundle, resample
from schemas.models import (
    AgentPrediction,
    AnalysisJob,
    DetectionFrame,
    PredictionBundle,
    Track,
    TrackPoint,
    TrackSequence,
)
from sim.dynamics.engine import simulate
from sim.interventions.runner import run_counterfactuals
from sim.optimizer.ranker import rank_strategies
from sim.risk.risk_field import build_risk_field
from sim.scenario.generator import generate_scenario

ROOT = Path(__file__).resolve().parents[2]


def _track_sequence(scenario, result) -> TrackSequence:
    tracks = []
    for sim_track in result.tracks:
        points = [
            TrackPoint(
                timestamp_ms=p["timestamp_ms"],
                x=p["x"],
                y=p["y"],
                position_unit="m",
                speed_mps=p["speed_mps"],
                heading_rad=p["heading_rad"],
                observed=True,
            )
            for p in sim_track.points
        ]
        tracks.append(Track(track_id=sim_track.agent_id, **{"class": sim_track.class_name}, points=points))
    return TrackSequence(
        run_id=result.run_id,
        scenario_id=result.scenario_id,
        model_version="kinematics-cv-0.1",
        risk_rule_version=None,
        coordinate_mode="GROUND_METRIC",
        timestamp_ms=0,
        tracks=tracks,
    )


def _predictions(scenario, tracks: TrackSequence) -> PredictionBundle:
    agents: list[AgentPrediction] = []
    for track in tracks.tracks:
        series = TrackSeries(
            track.track_id,
            track.class_name.value,
            np.array([p.timestamp_ms for p in track.points], dtype=float),
            np.array([p.x for p in track.points], dtype=float),
            np.array([p.y for p in track.points], dtype=float),
            np.array([p.observed for p in track.points], dtype=bool),
        )
        series = resample(series, 200)
        if len(series.t_ms) < 33:
            continue
        bundle = build_bundle(
            series,
            anchor_idx=20,
            method="cv",
            history_steps=12,
            horizon_steps=20,
            dt_ms=200,
            model_version="cv-baseline-0.1",
            run_id=scenario.run_id,
            scenario_id=scenario.scenario_id or scenario.name,
        )
        agents.append(bundle.agents[0])
    if not agents:
        raise RuntimeError("not enough simulation points for prediction")
    return PredictionBundle(
        run_id=scenario.run_id,
        scenario_id=scenario.scenario_id,
        model_version="cv-baseline-0.1",
        risk_rule_version=None,
        coordinate_mode="GROUND_METRIC",
        timestamp_ms=agents[0].history[-1].timestamp_ms,
        dt_ms=200,
        agents=agents,
    )


def _detections() -> DetectionFrame:
    path = ROOT / "samples" / "detection.json"
    return DetectionFrame.model_validate(json.loads(path.read_text(encoding="utf-8")))


def build_demo() -> dict:
    scenario = generate_scenario(42, split="demo")
    keep = simulate(scenario, "KEEP", horizon_s=8.0, dt_s=0.1)
    tracks = _track_sequence(scenario, keep)
    predictions = _predictions(scenario, tracks)
    risk = build_risk_field(scenario, keep)
    counterfactual = rank_strategies(
        run_counterfactuals(scenario, horizon_s=8.0, dt_s=0.1)
    )
    job = AnalysisJob(
        run_id=scenario.run_id,
        scenario_id=scenario.scenario_id,
        model_version="kinematics-cv-0.1",
        risk_rule_version="risk-v0.1",
        coordinate_mode="GROUND_METRIC",
        timestamp_ms=0,
        job_id="job_demo_001",
        status="succeeded",
        video_uri="obs://zhixun-demo/videos/demo_cross.mp4",
        error_message=None,
        result_uris={
            "detections": "mock://run_demo/detections",
            "tracks": "mock://run_demo/tracks",
            "predictions": "mock://run_demo/predictions",
            "risk": "mock://run_demo/risk",
            "counterfactuals": "mock://run_demo/counterfactuals",
        },
    )
    return {
        "scenario": scenario.model_dump(by_alias=True, mode="json"),
        "tracks": tracks.model_dump(by_alias=True, mode="json"),
        "predictions": predictions.model_dump(by_alias=True, mode="json"),
        "risk": risk.model_dump(by_alias=True, mode="json"),
        "counterfactuals": counterfactual.model_dump(by_alias=True, mode="json"),
        "detections": _detections().model_dump(by_alias=True, mode="json"),
        "job": job.model_dump(by_alias=True, mode="json"),
    }
