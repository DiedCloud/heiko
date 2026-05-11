import asyncio
import hashlib
from collections.abc import Awaitable, Callable
from time import perf_counter
from typing import Any

from src.domain.task import QueuedTask, TaskResult


TaskHandler = Callable[[QueuedTask], Awaitable[dict[str, Any]]]


class TaskExecutor:
    def __init__(self, max_sleep_seconds: float) -> None:
        self.max_sleep_seconds = max_sleep_seconds
        self._handlers: dict[str, TaskHandler] = {
            "echo": self._echo,
            "sum": self._sum,
            "sleep": self._sleep,
            "hash": self._hash,
        }

    def list_operations(self) -> list[str]:
        return sorted(self._handlers)

    async def execute(self, task: QueuedTask) -> TaskResult:
        started_at = perf_counter()
        try:
            operation = str(task.payload.get("operation", "echo"))
            handler = self._handlers.get(operation, self._echo)
            output = await handler(task)
            return TaskResult(
                output=output,
                duration_seconds=perf_counter() - started_at,
            )
        except Exception as error:
            return TaskResult(
                output={},
                duration_seconds=perf_counter() - started_at,
                success=False,
                error=str(error),
            )

    async def _echo(self, task: QueuedTask) -> dict[str, Any]:
        return {"payload": task.payload, "features": task.features}

    async def _sum(self, task: QueuedTask) -> dict[str, Any]:
        values = task.payload.get("values", [])
        if not isinstance(values, list):
            raise ValueError("payload.values must be a list")
        total = sum(float(value) for value in values)
        return {"sum": total, "count": len(values)}

    async def _sleep(self, task: QueuedTask) -> dict[str, Any]:
        seconds = float(task.payload.get("seconds", 0))
        actual_seconds = min(max(seconds, 0.0), self.max_sleep_seconds)
        await asyncio.sleep(actual_seconds)
        return {"slept_seconds": actual_seconds}

    async def _hash(self, task: QueuedTask) -> dict[str, Any]:
        value = str(task.payload.get("value", task.payload))
        digest = hashlib.sha256(value.encode("utf-8")).hexdigest()
        return {"sha256": digest}
