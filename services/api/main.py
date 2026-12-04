"""B-07 FastAPI service.

Mock mode is the default: it builds a deterministic demo run from the local
simulator. Set DATABASE_URL to point at MySQL on ECS; Redis is intentionally
optional so the API can run before the queue is configured.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from schemas.models import AnalysisJob, ReviewRecord
from services.api.demo import build_demo
from services.api.schemas import JobCreateRequest, PresignRequest, ReviewRequest
from services.api.store import JobStore

ROOT = Path(__file__).resolve().parents[2]


def create_app(store: JobStore | None = None) -> FastAPI:
    app = FastAPI(title="智巡卫士 2.0 API", version="0.2.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    db = store or JobStore()
    demo = build_demo()
    demo_run_id = demo["tracks"]["run_id"]
    if db.get_run(demo_run_id) is None:
        db.save_run(demo_run_id, demo)
    demo_job = AnalysisJob.model_validate(demo["job"])
    if db.get_job(demo_job.job_id) is None:
        db.save_job(demo_job)

    @app.get("/v1/health")
    def health() -> dict:
        return {"status": "ok", "mode": "mock", "run_id": demo_run_id}

    @app.get("/v1/dashboard/summary")
    def dashboard_summary() -> dict:
        return {
            "run_id": demo_run_id,
            "scenario_id": demo["scenario"]["scenario_id"],
            "risk_index": demo["risk"]["metrics"]["scene_risk_index"],
            "recommended_strategy": demo["counterfactuals"]["recommended_strategy"],
            "no_feasible_strategy": demo["counterfactuals"]["no_feasible_strategy"],
            "n_tracks": len(demo["tracks"]["tracks"]),
            "n_risk_cells": len(demo["risk"]["grid"]),
            "labels": {
                "detection": "检测事实",
                "prediction": "模型预测",
                "simulation": "仿真推演",
                "review": "人工复核",
            },
        }

    @app.get("/v1/scenarios")
    def list_scenarios() -> list[dict]:
        return [demo["scenario"]]

    @app.get("/v1/scenarios/{scenario_id}")
    def get_scenario(scenario_id: str) -> dict:
        if scenario_id != demo["scenario"]["scenario_id"]:
            raise HTTPException(status_code=404, detail="scenario not found")
        return demo["scenario"]

    @app.post("/v1/jobs", response_model=AnalysisJob)
    def create_job(request: JobCreateRequest) -> AnalysisJob:
        run_id = request.run_id or demo_run_id
        run = db.get_run(run_id)
        if run is None:
            run_id = demo_run_id
            run = demo
        job_id = f"job_{int(time.time() * 1000)}"
        job = AnalysisJob(
            run_id=run_id,
            scenario_id=request.scenario_id or run["scenario"]["scenario_id"],
            model_version=run["tracks"]["model_version"],
            risk_rule_version=run["risk"]["risk_rule_version"],
            coordinate_mode=run["tracks"]["coordinate_mode"],
            timestamp_ms=0,
            job_id=job_id,
            status="succeeded",
            video_uri=request.video_uri or "mock://video/demo.mp4",
            error_message=None,
            result_uris={
                "detections": f"mock://{run_id}/detections",
                "tracks": f"mock://{run_id}/tracks",
                "predictions": f"mock://{run_id}/predictions",
                "risk": f"mock://{run_id}/risk",
                "counterfactuals": f"mock://{run_id}/counterfactuals",
            },
        )
        db.save_job(job)
        return job

    @app.get("/v1/jobs/{job_id}", response_model=AnalysisJob)
    def get_job(job_id: str) -> AnalysisJob:
        job = db.get_job(job_id)
        if job is None:
            raise HTTPException(status_code=404, detail="job not found")
        return job

    def _run_part(run_id: str, key: str) -> dict:
        run = db.get_run(run_id)
        if run is None:
            raise HTTPException(status_code=404, detail="run not found")
        return run[key]

    @app.get("/v1/runs/{run_id}/detections")
    def detections(run_id: str) -> dict:
        return _run_part(run_id, "detections")

    @app.get("/v1/runs/{run_id}/tracks")
    def tracks(run_id: str) -> dict:
        return _run_part(run_id, "tracks")

    @app.get("/v1/runs/{run_id}/predictions")
    def predictions(run_id: str) -> dict:
        return _run_part(run_id, "predictions")

    @app.get("/v1/runs/{run_id}/risk")
    def risk(run_id: str) -> dict:
        return _run_part(run_id, "risk")

    @app.get("/v1/runs/{run_id}/counterfactuals")
    def counterfactuals(run_id: str) -> dict:
        return _run_part(run_id, "counterfactuals")

    @app.post("/v1/jobs/{job_id}/reviews", response_model=ReviewRecord)
    def create_review(job_id: str, request: ReviewRequest) -> ReviewRecord:
        job = db.get_job(job_id)
        if job is None:
            raise HTTPException(status_code=404, detail="job not found")
        review = ReviewRecord(
            job_id=job_id,
            run_id=job.run_id,
            decision=request.decision,
            reviewer=request.reviewer,
            comment=request.comment,
            timestamp_ms=int(time.time() * 1000),
        )
        db.save_review(review)
        return review

    @app.get("/v1/jobs/{job_id}/reviews", response_model=list[ReviewRecord])
    def get_reviews(job_id: str) -> list[ReviewRecord]:
        if db.get_job(job_id) is None:
            raise HTTPException(status_code=404, detail="job not found")
        return db.list_reviews(job_id)

    @app.post("/v1/obs/presign")
    def presign(request: PresignRequest) -> dict:
        # Mock URL; production replaces this with an OBS presigned PUT and a
        # private bucket policy. Never return AK/SK to the browser.
        return {
            "upload_url": f"mock://obs/upload/{request.filename}",
            "video_uri": f"obs://zhixun-demo/videos/{request.filename}",
            "expires_in": 900,
            "mock": True,
        }

    @app.get("/v1/experiments")
    def experiments() -> dict:
        report = ROOT / "reports" / "trajectory_baseline.json"
        metrics = {"ade_m": None, "fde_m": None, "scenario_count": 1}
        if report.exists():
            data = json.loads(report.read_text(encoding="utf-8"))
            cv = data.get("methods", {}).get("cv", {}).get("by_class", {}).get("forklift", {})
            metrics.update({"ade_m": cv.get("ade_m"), "fde_m": cv.get("fde_m")})
        return {
            "metrics": metrics,
            "risk_reduction": None,
            "adoption_rate": None,
            "note": "演示数据；ADE/FDE 来自单 run smoke，不是泛化基准。",
        }

    return app


app = create_app()
