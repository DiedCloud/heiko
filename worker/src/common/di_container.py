from src.common.singleton import SingletonMeta
from src.config import Settings
from src.domain.executor import TaskExecutor
from src.integration.balancer_client import BalancerClient
from src.service.worker_service import WorkerService


class DIContainer(metaclass=SingletonMeta):
    balancer_client: BalancerClient
    executor: TaskExecutor
    worker_service: WorkerService

    def register_resources(self, settings: Settings) -> None:
        self.balancer_client = BalancerClient(
            base_url=settings.balancer_url,
            timeout_seconds=settings.request_timeout_seconds,
        )
        self.executor = TaskExecutor(max_sleep_seconds=settings.max_sleep_seconds)
        self.worker_service = WorkerService(
            settings=settings,
            balancer_client=self.balancer_client,
            executor=self.executor,
        )

    async def start(self) -> None:
        await self.worker_service.start()

    async def unregister_resources(self) -> None:
        await self.worker_service.stop()
        await self.balancer_client.close()
        del self.worker_service
        del self.executor
        del self.balancer_client

    def get_worker_service(self) -> WorkerService:
        return self.worker_service


di = DIContainer()
