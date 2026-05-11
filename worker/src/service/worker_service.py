import asyncio
from contextlib import suppress

from pydantic import AnyHttpUrl

from src.config import Settings
from src.domain.executor import TaskExecutor
from src.domain.task import QueuedTask, TaskResult
from src.domain.worker import WorkerRuntimeStats
from src.integration.balancer_client import BalancerClient, WorkerRegistration, WorkerRouteRegistration


class WorkerService:
    def __init__(
        self,
        settings: Settings,
        balancer_client: BalancerClient,
        executor: TaskExecutor,
    ) -> None:
        self.settings = settings
        self.balancer_client = balancer_client
        self.executor = executor
        self.stats = WorkerRuntimeStats(worker_id=settings.worker_id)
        self._polling_task: asyncio.Task[None] | None = None
        self._stop_event = asyncio.Event()

    async def start(self) -> None:
        """Register worker and start polling according to settings."""
        if self.settings.auto_register:
            await self.register()
        if self.settings.auto_poll:
            self.start_polling()

    async def stop(self) -> None:
        self._stop_event.set()
        await self.stop_polling()

    async def register(self) -> None:
        """Register worker capabilities and scheduling parameters in balancer."""
        await self.balancer_client.register_worker(
            WorkerRegistration(
                id=self.settings.worker_id,
                endpoint_url=self._endpoint_url(),
                weight=self.settings.weight,
                cost_rate=self.settings.cost_rate,
                routes=self._registered_routes(),
            )
        )
        self.stats.registered = True

    def start_polling(self) -> None:
        """Start background long-poll loop if it is not already running."""
        if self._polling_task is not None and not self._polling_task.done():
            return
        self._stop_event.clear()
        self.stats.polling = True
        self._polling_task = asyncio.create_task(self._poll_loop())

    async def stop_polling(self) -> None:
        self._stop_event.set()
        if self._polling_task is not None:
            self._polling_task.cancel()
            with suppress(asyncio.CancelledError):
                await self._polling_task
        self.stats.polling = False

    async def execute_once(self) -> QueuedTask | None:
        """Fetch, execute, and complete at most one task from balancer."""
        task = await self.balancer_client.fetch_next_task(
            self.settings.worker_id,
            self.settings.next_task_wait_timeout_seconds,
        )
        if task is None:
            return None
        result = await self.execute_task(task)
        await self.balancer_client.complete_task(self.settings.worker_id, task.task_id, result)
        return task

    async def execute_task(self, task: QueuedTask) -> TaskResult:
        """Execute task locally and update runtime counters."""
        result = await self.executor.execute(task)
        self.stats.last_task_id = str(task.task_id)
        if result.success:
            self.stats.processed_tasks += 1
            self.stats.last_error = None
        else:
            self.stats.failed_tasks += 1
            self.stats.last_error = result.error
        return result

    def get_stats(self) -> WorkerRuntimeStats:
        return self.stats.model_copy()

    def list_operations(self) -> list[str]:
        return self.executor.list_operations()

    async def _poll_loop(self) -> None:
        try:
            while not self._stop_event.is_set():
                await self.execute_once()
        finally:
            self.stats.polling = False

    def _endpoint_url(self) -> AnyHttpUrl | None:
        if self.settings.public_url is not None:
            return self.settings.public_url
        return None

    def _registered_routes(self) -> list[WorkerRouteRegistration]:
        return [
            WorkerRouteRegistration(
                public_path=f"/api/{operation}",
                methods=["POST"],
                operation=operation,
                estimated_duration_seconds=self._estimated_duration(operation),
                description=f"Generated application endpoint handled by worker operation '{operation}'",
            )
            for operation in self.executor.list_operations()
        ]

    def _estimated_duration(self, operation: str) -> float:
        match operation:
            case "echo":
                return 0.1
            case "sum" | "hash":
                return 0.2
            case "sleep":
                return 1.0
            case _:
                return 1.0
