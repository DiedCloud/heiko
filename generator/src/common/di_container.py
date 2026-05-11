from src.common.singleton import SingletonMeta
from src.config import Settings
from src.domain.payload_factory import PayloadFactory
from src.integration.balancer_client import BalancerClient
from src.service.traffic_generator_service import TrafficGeneratorService


class DIContainer(metaclass=SingletonMeta):
    balancer_client: BalancerClient
    payload_factory: PayloadFactory
    traffic_generator_service: TrafficGeneratorService

    def register_resources(self, settings: Settings) -> None:
        self.balancer_client = BalancerClient(
            base_url=settings.balancer_url,
            timeout_seconds=settings.request_timeout_seconds,
            dry_run=settings.dry_run,
        )
        self.payload_factory = PayloadFactory()
        self.traffic_generator_service = TrafficGeneratorService(
            settings=settings,
            balancer_client=self.balancer_client,
            payload_factory=self.payload_factory,
        )

    async def unregister_resources(self) -> None:
        await self.traffic_generator_service.stop()
        await self.balancer_client.close()
        del self.traffic_generator_service
        del self.payload_factory
        del self.balancer_client

    def get_traffic_generator_service(self) -> TrafficGeneratorService:
        return self.traffic_generator_service


di = DIContainer()
