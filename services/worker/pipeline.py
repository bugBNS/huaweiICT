"""Worker-side pipeline wrapper (B-09).

The MVP uses the deterministic demo scene; the same entrypoint can accept a
real scenario once A's detections/tracks are stored in OBS.
"""

from __future__ import annotations

from services.api.demo import build_demo
from services.api.store import JobStore


def run_demo_pipeline(store: JobStore) -> dict:
    demo = build_demo()
    run_id = demo["tracks"]["run_id"]
    store.save_run(run_id, demo)
    job = demo["job"]
    # The demo job is already succeeded; re-saving through the store keeps the
    # same payload shape a real worker would write.
    from schemas.models import AnalysisJob

    store.save_job(AnalysisJob.model_validate(job))
    return job


def run_job(job_id: str, store: JobStore) -> dict | None:
    from schemas.models import AnalysisJob

    job = store.get_job(job_id)
    if job is None:
        return None
    if job.status.value in {"queued", "pending"}:
        # MVP: run the deterministic demo and attach its result URIs.
        demo = build_demo()
        run_id = demo["tracks"]["run_id"]
        store.save_run(run_id, demo)
        job = job.model_copy(update={"status": "succeeded", "run_id": run_id})
        store.save_job(job)
    return job.model_dump(by_alias=True, mode="json")
