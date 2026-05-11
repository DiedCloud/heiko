from fastapi.testclient import TestClient

from src.config import AlgorithmName, Settings
from src.domain.estimator import DurationEstimator
from src.main import create_app


def make_client(algorithm: AlgorithmName = AlgorithmName.ROUND_ROBIN) -> TestClient:
    settings = Settings(algorithm=algorithm)
    return TestClient(create_app(settings))


def register_workers(client: TestClient) -> None:
    routes = [
        {
            "public_path": "/api/sum",
            "methods": ["POST"],
            "operation": "sum",
            "estimated_duration_seconds": 0.2,
        },
        {
            "public_path": "/api/hash",
            "methods": ["POST"],
            "operation": "hash",
            "estimated_duration_seconds": 0.2,
        },
    ]
    response = client.post(
        "/workers",
        json={"id": "worker-a", "weight": 1, "cost_rate": 1.0, "routes": routes},
    )
    assert response.status_code == 201
    response = client.post(
        "/workers",
        json={"id": "worker-b", "weight": 2, "cost_rate": 2.0, "routes": routes},
    )
    assert response.status_code == 201


def test_round_robin_assigns_tasks_to_worker_queues() -> None:
    with make_client() as client:
        register_workers(client)

        first = client.post("/tasks", json={"payload": {"n": 1}}).json()
        second = client.post("/tasks", json={"payload": {"n": 2}}).json()
        third = client.post("/tasks", json={"payload": {"n": 3}}).json()

        assert [first["worker_id"], second["worker_id"], third["worker_id"]] == [
            "worker-a",
            "worker-b",
            "worker-a",
        ]

        next_for_a = client.post("/workers/worker-a/tasks/next")
        assert next_for_a.status_code == 200
        assert next_for_a.json()["task_id"] == first["task_id"]

        next_for_b = client.post("/workers/worker-b/tasks/next")
        assert next_for_b.status_code == 200
        assert next_for_b.json()["task_id"] == second["task_id"]


def test_weighted_round_robin_uses_worker_weights() -> None:
    with make_client(AlgorithmName.WEIGHTED_ROUND_ROBIN) as client:
        register_workers(client)

        assigned = [
            client.post("/tasks", json={"payload": {"n": index}}).json()["worker_id"]
            for index in range(6)
        ]

        assert assigned == [
            "worker-a",
            "worker-b",
            "worker-b",
            "worker-a",
            "worker-b",
            "worker-b",
        ]


def test_cost_aware_prefers_lower_queue_cost() -> None:
    with make_client(AlgorithmName.COST_AWARE) as client:
        register_workers(client)

        first = client.post(
            "/tasks",
            json={"payload": {"n": 1}, "estimated_duration_seconds": 10.0},
        ).json()
        second = client.post(
            "/tasks",
            json={"payload": {"n": 2}, "estimated_duration_seconds": 10.0},
        ).json()

        assert first["worker_id"] == "worker-a"
        assert second["worker_id"] == "worker-b"


def test_cost_aware_uses_worker_specific_estimates() -> None:
    class FakeEstimator(DurationEstimator):
        def predict_for_workers(
            self,
            worker_vectors: dict[str, dict[str, float]],
            default_seconds: float,
        ) -> dict[str, float]:
            return {
                worker_id: 1.0 if worker_id == "worker-b" else 10.0
                for worker_id in worker_vectors
            }

        def observe(self, vector: dict[str, float], actual_seconds: float) -> None:
            return None

    with make_client(AlgorithmName.COST_AWARE) as client:
        register_workers(client)
        client.app.state.di.task_service.estimator = FakeEstimator()

        accepted = client.post("/tasks", json={"payload": {"n": 1}}).json()

        assert accepted["worker_id"] == "worker-b"


def test_completion_updates_response_time_and_stats() -> None:
    with make_client() as client:
        register_workers(client)

        accepted = client.post("/tasks", json={"payload": {"n": 1}}).json()
        queued = client.post(f"/workers/{accepted['worker_id']}/tasks/next").json()
        completed = client.post(
            f"/workers/{accepted['worker_id']}/tasks/{queued['task_id']}/complete",
            json={"actual_duration_seconds": 2.5, "success": True},
        )

        assert completed.status_code == 200
        assert completed.json()["status"] == "completed"

        stats = client.get("/stats").json()
        assert stats["accepted_tasks"] == 1
        assert stats["dispatched_tasks"] == 1
        assert stats["completed_tasks"] == 1
        worker = next(item for item in stats["workers"] if item["id"] == accepted["worker_id"])
        assert worker["avg_response_time_seconds"] == 2.5
        assert worker["total_actual_duration_seconds"] == 2.5
        assert worker["total_actual_cost"] == 2.5
        assert stats["avg_response_time_seconds"] == 2.5
        assert stats["total_actual_duration_seconds"] == 2.5
        assert stats["total_actual_cost"] == 2.5


def test_completion_uses_arithmetic_average_response_time() -> None:
    with make_client() as client:
        register_workers(client)

        first = client.post("/tasks", json={"payload": {"n": 1}}).json()
        first_queued = client.post(f"/workers/{first['worker_id']}/tasks/next").json()
        client.post(
            f"/workers/{first['worker_id']}/tasks/{first_queued['task_id']}/complete",
            json={"actual_duration_seconds": 2.0, "success": True},
        )

        second = client.post("/tasks", json={"payload": {"n": 2}}).json()
        second_queued = client.post(f"/workers/{second['worker_id']}/tasks/next").json()
        client.post(
            f"/workers/{second['worker_id']}/tasks/{second_queued['task_id']}/complete",
            json={"actual_duration_seconds": 4.0, "success": True},
        )

        stats = client.get("/stats").json()
        assert stats["avg_response_time_seconds"] == 3.0
        assert stats["total_actual_duration_seconds"] == 6.0
        assert stats["total_actual_cost"] == 10.0

        worker_a = next(item for item in stats["workers"] if item["id"] == "worker-a")
        worker_b = next(item for item in stats["workers"] if item["id"] == "worker-b")
        assert worker_a["avg_response_time_seconds"] == 2.0
        assert worker_a["total_actual_cost"] == 2.0
        assert worker_b["avg_response_time_seconds"] == 4.0
        assert worker_b["total_actual_cost"] == 8.0


def test_application_api_accepts_regular_sum_request() -> None:
    with make_client() as client:
        register_workers(client)

        response = client.post("/api/sum", json={"values": [1, 2, 3]})

        assert response.status_code == 202
        body = response.json()
        assert body["worker_id"] == "worker-a"
        queued = client.post(f"/workers/{body['worker_id']}/tasks/next").json()
        assert queued["payload"] == {"operation": "sum", "values": [1.0, 2.0, 3.0]}
