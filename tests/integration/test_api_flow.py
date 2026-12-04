from __future__ import annotations

from fastapi.testclient import TestClient

from services.api.main import create_app
from services.api.store import JobStore


def _client() -> TestClient:
    return TestClient(create_app(JobStore("sqlite:///:memory:")))


def test_health_and_dashboard() -> None:
    client = _client()
    assert client.get("/v1/health").json()["status"] == "ok"
    summary = client.get("/v1/dashboard/summary")
    assert summary.status_code == 200
    assert summary.json()["run_id"] == "run_0042"
    assert summary.json()["labels"]["simulation"] == "仿真推演"


def test_create_job_and_read_results() -> None:
    client = _client()
    created = client.post("/v1/jobs", json={"video_uri": "obs://demo/test.mp4"})
    assert created.status_code == 200
    job = created.json()
    assert job["status"] == "succeeded"
    assert client.get(f"/v1/jobs/{job['job_id']}").json()["job_id"] == job["job_id"]
    for part in ("tracks", "predictions", "risk", "counterfactuals"):
        assert client.get(f"/v1/runs/{job['run_id']}/{part}").status_code == 200


def test_review_confirm_and_reject_requires_reason() -> None:
    client = _client()
    job = client.post("/v1/jobs", json={}).json()
    ok = client.post(
        f"/v1/jobs/{job['job_id']}/reviews",
        json={"decision": "confirm", "reviewer": "operator_c", "comment": "接受仿真建议"},
    )
    assert ok.status_code == 200
    assert ok.json()["decision"] == "confirm"
    assert client.get(f"/v1/jobs/{job['job_id']}/reviews").json()[0]["reviewer"] == "operator_c"

    bad = client.post(
        f"/v1/jobs/{job['job_id']}/reviews",
        json={"decision": "reject", "reviewer": "operator_c", "comment": ""},
    )
    assert bad.status_code == 422


def test_presign_is_mock_and_never_returns_keys() -> None:
    client = _client()
    response = client.post("/v1/obs/presign", json={"filename": "demo.mp4"})
    assert response.status_code == 200
    body = response.json()
    assert body["mock"] is True
    assert "upload_url" in body
    assert "AK" not in response.text and "SK" not in response.text
