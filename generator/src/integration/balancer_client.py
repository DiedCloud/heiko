import httpx
from pydantic import AnyHttpUrl

from src.domain.task import AcceptedTask, GeneratedTask


class BalancerClient:
    def __init__(self, base_url: AnyHttpUrl, timeout_seconds: float, dry_run: bool) -> None:
        self.base_url = str(base_url).rstrip("/")
        self.dry_run = dry_run
        self._client = httpx.AsyncClient(timeout=timeout_seconds)

    async def close(self) -> None:
        await self._client.aclose()

    async def submit_task(self, task: GeneratedTask) -> AcceptedTask:
        if self.dry_run:
            return AcceptedTask(
                task_id=task.id,
                worker_id="dry-run-worker",
                status="queued",
                estimated_duration_seconds=task.estimated_duration_seconds or 0.0,
                queue_position=1,
            )

        operation = str(task.payload.get("operation", "echo"))
        response = await self._client.post(
            f"{self.base_url}/api/{operation}",
            json=self._application_payload(task),
        )
        response.raise_for_status()
        return AcceptedTask.model_validate(response.json())

    def _application_payload(self, task: GeneratedTask) -> dict[str, object]:
        operation = str(task.payload.get("operation", "echo"))
        match operation:
            case "sum":
                return {"values": task.payload.get("values", [])}
            case "sleep":
                return {"seconds": task.payload.get("seconds", 0)}
            case "hash":
                return {"value": task.payload.get("value", "")}
            case _:
                return {
                    "message": task.payload.get("message"),
                    "data": {
                        key: value
                        for key, value in task.payload.items()
                        if key not in {"operation", "message"}
                    },
                }
