from fastapi.testclient import TestClient

from src.config import Settings
from src.main import create_app


def make_client() -> TestClient:
    settings = Settings(auto_register=False, auto_poll=False)
    return TestClient(create_app(settings))


def test_healthcheck() -> None:
    with make_client() as client:
        response = client.get("/healthcheck")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_operations_are_exposed() -> None:
    with make_client() as client:
        response = client.get("/operations")

    assert response.status_code == 200
    assert response.json()["operations"] == ["echo", "hash", "sleep", "sum"]


def test_execute_sum_task() -> None:
    with make_client() as client:
        response = client.post(
            "/tasks/execute",
            json={
                "task": {
                    "task_id": "00000000-0000-0000-0000-000000000001",
                    "worker_id": "worker-1",
                    "payload": {"operation": "sum", "values": [1, 2, 3.5]},
                    "features": {},
                    "estimated_duration_seconds": 1.0,
                }
            },
        )

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["output"] == {"sum": 6.5, "count": 3}


def test_stats_are_updated_after_direct_execution() -> None:
    with make_client() as client:
        response = client.post(
            "/tasks/execute",
            json={
                "task": {
                    "task_id": "00000000-0000-0000-0000-000000000002",
                    "worker_id": "worker-1",
                    "payload": {"operation": "echo", "value": "x"},
                    "features": {"size": 1.0},
                    "estimated_duration_seconds": 1.0,
                }
            },
        )
        stats = client.get("/stats")

    assert response.status_code == 200
    assert stats.json()["processed_tasks"] == 1
    assert stats.json()["last_task_id"] == "00000000-0000-0000-0000-000000000002"
