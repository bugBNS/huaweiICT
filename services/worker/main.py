"""Minimal Redis worker loop (B-07/B-09)."""

from __future__ import annotations

import logging
import os

from services.api.store import JobStore
from services.worker.pipeline import run_job
from services.worker.queue import dequeue

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("zhixun.worker")


def main() -> None:
    store = JobStore(os.getenv("DATABASE_URL"))
    logger.info("worker started")
    while True:
        job_id = dequeue(timeout_s=5)
        if not job_id:
            continue
        logger.info("processing job %s", job_id)
        try:
            run_job(job_id, store)
        except Exception:
            logger.exception("job failed: %s", job_id)


if __name__ == "__main__":
    main()
