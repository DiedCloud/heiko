from uuid import UUID

import httpx
from pydantic import AnyHttpUrl, BaseModel

from src.domain.task import QueuedTask, TaskResult


class WorkerRegistration(BaseModel):
    id: str
    endpoint_url: AnyHttpUrl | None = None
    weight: int
    cost_rate: float
    routes: list["WorkerRouteRegistration"]


class WorkerRouteRegistration(BaseModel):
    public_path: str
    methods: list[str]
    operation: str
    estimated_duration_seconds: float | None = None
    description: str | None = None


class TaskCompletion(BaseModel):
    actual_duration_seconds: float
    success: bool
    error: str | None = None


class BalancerClient:
    def __init__(self, base_url: AnyHttpUrl, timeout_seconds: float) -> None:
        self.base_url = str(base_url).rstrip("/")
        self._client = httpx.AsyncClient(timeout=timeout_seconds)

    async def close(self) -> None:
        await self._client.aclose()

    async def register_worker(self, registration: WorkerRegistration) -> None:
        response = await self._client.post(
            f"{self.base_url}/workers",
            json=registration.model_dump(mode="json"),
        )
        response.raise_for_status()

    async def fetch_next_task(
        self,
        worker_id: str,
        wait_timeout_seconds: float,
    ) -> QueuedTask | None:
        response = await self._client.post(
            f"{self.base_url}/workers/{worker_id}/tasks/next",
            params={"wait_timeout_seconds": wait_timeout_seconds},
        )
        response.raise_for_status()
        data = response.json()
        return QueuedTask.model_validate(data) if data is not None else None

    async def complete_task(self, worker_id: str, task_id: UUID, result: TaskResult) -> None:
        payload = TaskCompletion(
            actual_duration_seconds=max(result.duration_seconds, 0.000001),
            success=result.success,
            error=result.error,
        )
        response = await self._client.post(
            f"{self.base_url}/workers/{worker_id}/tasks/{task_id}/complete",
            json=payload.model_dump(mode="json"),
        )
        response.raise_for_status()
