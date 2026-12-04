"""Persistence facade used by the API tests and production MySQL adapter."""

from __future__ import annotations

from sqlalchemy import select

from schemas.models import AnalysisJob, ReviewRecord
from services.api.db import JobRow, ReviewRow, RunRow, make_engine, make_session_factory


class JobStore:
    def __init__(self, database_url: str | None = None):
        self.engine = make_engine(database_url)
        self.Session = make_session_factory(self.engine)

    def save_job(self, job: AnalysisJob) -> None:
        payload = job.model_dump(by_alias=True, mode="json")
        with self.Session() as session:
            row = session.get(JobRow, job.job_id)
            if row is None:
                session.add(JobRow(job_id=job.job_id, payload=payload))
            else:
                row.payload = payload
            session.commit()

    def get_job(self, job_id: str) -> AnalysisJob | None:
        with self.Session() as session:
            row = session.get(JobRow, job_id)
            return None if row is None else AnalysisJob.model_validate(row.payload)

    def save_run(self, run_id: str, payload: dict) -> None:
        with self.Session() as session:
            row = session.get(RunRow, run_id)
            if row is None:
                session.add(RunRow(run_id=run_id, payload=payload))
            else:
                row.payload = payload
            session.commit()

    def get_run(self, run_id: str) -> dict | None:
        with self.Session() as session:
            row = session.get(RunRow, run_id)
            return None if row is None else row.payload

    def save_review(self, review: ReviewRecord) -> None:
        with self.Session() as session:
            session.add(ReviewRow(job_id=review.job_id, payload=review.model_dump(mode="json")))
            session.commit()

    def list_reviews(self, job_id: str) -> list[ReviewRecord]:
        with self.Session() as session:
            rows = session.scalars(
                select(ReviewRow).where(ReviewRow.job_id == job_id).order_by(ReviewRow.id)
            ).all()
            return [ReviewRecord.model_validate(row.payload) for row in rows]
