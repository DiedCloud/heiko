import asyncio
from contextlib import suppress

from src.config import Settings
from src.domain.payload_factory import PayloadFactory
from src.domain.profile import TrafficProfileName
from src.domain.stats import GeneratorStats
from src.domain.task import AcceptedTask, GeneratedTask, WorkerOperation
from src.integration.balancer_client import BalancerClient


class TrafficGeneratorService:
    def __init__(
        self,
        settings: Settings,
        balancer_client: BalancerClient,
        payload_factory: PayloadFactory,
    ) -> None:
        self.settings = settings
        self.balancer_client = balancer_client
        self.payload_factory = payload_factory
        self.stats = GeneratorStats()
        self._background_task: asyncio.Task[None] | None = None
        self._stop_event = asyncio.Event()

    def list_profiles(self) -> list[str]:
        return self.payload_factory.list_profiles()

    def list_operations(self) -> list[str]:
        return self.payload_factory.list_operations()

    def get_stats(self) -> GeneratorStats:
        return self.stats.model_copy()

    def build_task(
        self,
        profile: TrafficProfileName,
        operation: WorkerOperation | None = None,
    ) -> GeneratedTask:
        """Create one request payload from profile without sending it."""
        return self.payload_factory.build_task(profile, operation)

    async def submit_once(
        self,
        profile: TrafficProfileName,
        operation: WorkerOperation | None = None,
    ) -> AcceptedTask:
        """Generate one request and submit it to the balancer."""
        task = self.build_task(profile, operation)
        self.stats.generated_tasks += 1
        try:
            accepted_task = await self.balancer_client.submit_task(task)
            self.stats.accepted_tasks += 1
            self.stats.last_error = None
            return accepted_task
        except Exception as error:
            self.stats.failed_requests += 1
            self.stats.last_error = str(error)
            raise

    def start(
        self,
        profile: TrafficProfileName,
        rate_per_second: float,
        total_requests: int | None,
    ) -> None:
        """Start background request generation with bounded rate."""
        self.stop_background_task()
        safe_rate = min(rate_per_second, self.settings.max_rate_per_second)
        self._stop_event.clear()
        self.stats.running = True
        self.stats.active_profile = profile.value
        self._background_task = asyncio.create_task(
            self._run_profile(profile, safe_rate, total_requests)
        )

    async def stop(self) -> None:
        """Stop background request generation if it is running."""
        self._stop_event.set()
        if self._background_task is not None:
            self._background_task.cancel()
            with suppress(asyncio.CancelledError):
                await self._background_task
        self.stats.running = False
        self.stats.active_profile = None

    def stop_background_task(self) -> None:
        if self._background_task is not None and not self._background_task.done():
            self._background_task.cancel()

    async def _run_profile(
        self,
        profile: TrafficProfileName,
        rate_per_second: float,
        total_requests: int | None,
    ) -> None:
        interval_seconds = 1 / rate_per_second
        sent_requests = 0
        try:
            while not self._stop_event.is_set():
                if total_requests is not None and sent_requests >= total_requests:
                    break
                with suppress(Exception):
                    await self.submit_once(profile)
                sent_requests += 1
                await asyncio.sleep(interval_seconds)
        finally:
            self.stats.running = False
            self.stats.active_profile = None
