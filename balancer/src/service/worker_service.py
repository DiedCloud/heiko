from datetime import UTC, datetime

from pydantic import AnyHttpUrl

from src.domain.model.worker import Worker
from src.exceptions import WorkerNotFoundError
from src.integration.repository.balancer_repository import BalancerRepository


class WorkerService:
    def __init__(self, repository: BalancerRepository) -> None:
        self.repository = repository

    def register_worker(self, worker: Worker) -> Worker:
        """Create or refresh worker registration and supported application routes."""
        existing_worker = self.repository.get_worker(worker.id)
        if existing_worker is None:
            return self.repository.add_worker(worker).model_copy()

        existing_worker.endpoint_url = worker.endpoint_url
        existing_worker.weight = worker.weight
        existing_worker.cost_rate = worker.cost_rate
        existing_worker.routes = worker.routes
        existing_worker.active = True
        existing_worker.last_seen_at = datetime.now(UTC)
        return existing_worker.model_copy()

    def patch_worker(
        self,
        worker_id: str,
        endpoint_url: AnyHttpUrl | None = None,
        weight: int | None = None,
        cost_rate: float | None = None,
        active: bool | None = None,
        routes: list[object] | None = None,
    ) -> Worker:
        """Update mutable worker fields without replacing queue statistics."""
        worker = self.get_worker_or_raise(worker_id)
        if endpoint_url is not None:
            worker.endpoint_url = endpoint_url
        if weight is not None:
            worker.weight = weight
        if cost_rate is not None:
            worker.cost_rate = cost_rate
        if active is not None:
            worker.active = active
        if routes is not None:
            worker.routes = routes  # type: ignore[assignment]
        worker.last_seen_at = datetime.now(UTC)
        return worker.model_copy()

    def delete_worker(self, worker_id: str) -> None:
        """Deactivate worker so it stops receiving new tasks."""
        worker = self.get_worker_or_raise(worker_id)
        worker.active = False
        worker.last_seen_at = datetime.now(UTC)

    def list_workers(self) -> list[Worker]:
        """Return copies of all worker states."""
        return [worker.model_copy() for worker in self.repository.list_workers()]

    def get_worker(self, worker_id: str) -> Worker:
        return self.get_worker_or_raise(worker_id).model_copy()

    def get_worker_or_raise(self, worker_id: str) -> Worker:
        worker = self.repository.get_worker(worker_id)
        if worker is None:
            raise WorkerNotFoundError(f"worker {worker_id} is not found")
        return worker
