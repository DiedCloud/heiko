from fastapi.testclient import TestClient

from src.main import create_app


def test_predict_returns_default_without_history() -> None:
    with TestClient(create_app()) as client:
        response = client.post(
            "/predict",
            json={
                "worker_vectors": {
                    "worker-a": {"task::sleep_seconds": 0.3, "worker::worker-a": 1.0},
                    "worker-b": {"task::sleep_seconds": 0.3, "worker::worker-b": 1.0},
                },
                "default_seconds": 0.8,
            },
        )

        assert response.status_code == 200
        assert response.json()["predictions"] == {"worker-a": 0.8, "worker-b": 0.8}


def test_predict_uses_worker_specific_observations() -> None:
    with TestClient(create_app()) as client:
        client.post(
            "/observe",
            json={
                "vector": {"task::sleep_seconds": 0.3, "worker::worker-a": 1.0},
                "actual_duration_seconds": 0.25,
            },
        )
        client.post(
            "/observe",
            json={
                "vector": {"task::sleep_seconds": 0.3, "worker::worker-b": 1.0},
                "actual_duration_seconds": 0.9,
            },
        )

        response = client.post(
            "/predict",
            json={
                "worker_vectors": {
                    "worker-a": {"task::sleep_seconds": 0.3, "worker::worker-a": 1.0},
                    "worker-b": {"task::sleep_seconds": 0.3, "worker::worker-b": 1.0},
                },
                "default_seconds": 0.8,
            },
        )

        assert response.status_code == 200
        assert response.json()["predictions"]["worker-a"] == 0.25
        assert response.json()["predictions"]["worker-b"] == 0.9
