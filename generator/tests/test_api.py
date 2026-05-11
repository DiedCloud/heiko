from fastapi.testclient import TestClient

from src.config import Settings
from src.main import create_app


def make_client() -> TestClient:
    settings = Settings(dry_run=True)
    return TestClient(create_app(settings))


def test_healthcheck() -> None:
    with make_client() as client:
        response = client.get("/healthcheck")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_profiles_and_operations_are_exposed() -> None:
    with make_client() as client:
        profiles = client.get("/profiles")
        operations = client.get("/operations")

    assert profiles.status_code == 200
    assert "mixed" in profiles.json()["profiles"]
    assert operations.status_code == 200
    assert operations.json()["operations"] == ["echo", "sum", "sleep", "hash"]


def test_preview_generates_worker_supported_payload() -> None:
    with make_client() as client:
        response = client.post("/traffic/preview", json={"profile": "cpu_light", "operation": "sum"})

    assert response.status_code == 200
    body = response.json()
    assert body["payload"]["operation"] == "sum"
    assert "values" in body["payload"]
    assert body["estimated_duration_seconds"] == 0.2


def test_submit_once_dry_run_returns_accepted_task() -> None:
    with make_client() as client:
        response = client.post("/traffic/once", json={"profile": "echo"})
        stats = client.get("/stats")

    assert response.status_code == 202
    assert response.json()["worker_id"] == "dry-run-worker"
    assert stats.json()["generated_tasks"] == 1
    assert stats.json()["accepted_tasks"] == 1


def test_start_stop_background_generation() -> None:
    with make_client() as client:
        started = client.post(
            "/traffic/start",
            json={"profile": "mixed", "rate_per_second": 10, "total_requests": 1},
        )
        stopped = client.post("/traffic/stop")

    assert started.status_code == 202
    assert stopped.status_code == 202
