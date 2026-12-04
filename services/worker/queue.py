"""Redis List queue for B-07; falls back to an explicit error when absent."""

from __future__ import annotations

import os

QUEUE_KEY = "zhixun:analysis:queue"


def _client():
    import redis

    url = os.getenv("REDIS_URL")
    if not url:
        raise RuntimeError("REDIS_URL is not configured")
    return redis.Redis.from_url(url, decode_responses=True)


def enqueue(job_id: str) -> None:
    _client().lpush(QUEUE_KEY, job_id)


def dequeue(timeout_s: int = 5) -> str | None:
    item = _client().brpop(QUEUE_KEY, timeout=timeout_s)
    return None if item is None else item[1]
