from src.common.singleton import SingletonMeta
from src.config import Settings
from src.domain.estimator import DurationEstimator, ProvidedOrDefaultEstimator
from src.integration.estimator_client import HttpDurationEstimator
from src.integration.repository.balancer_repository import BalancerRepository
from src.service.algorithm_service import AlgorithmService
from src.service.config_service import ConfigService
from src.service.stats_service import StatsService
from src.service.task_service import TaskService
from src.service.worker_service import WorkerService


class DIContainer(metaclass=SingletonMeta):
    balancer_repository: BalancerRepository
    algorithm_service: AlgorithmService
    config_service: ConfigService
    worker_service: WorkerService
    task_service: TaskService
    stats_service: StatsService
    estimator: DurationEstimator

    def register_resources(self, settings: Settings) -> None:
        self.balancer_repository = BalancerRepository()
        self.algorithm_service = AlgorithmService()
        self.estimator = (
            HttpDurationEstimator(settings.estimator_url, settings.estimator_timeout_seconds)
            if settings.estimator_url is not None
            else ProvidedOrDefaultEstimator(settings.default_task_estimate_seconds)
        )
        self.config_service = ConfigService(
            algorithm=settings.algorithm,
            cost_aware_warmup_tasks=settings.cost_aware_warmup_tasks,
            cost_aware_warmup_strategy=settings.cost_aware_warmup_strategy,
            algorithm_service=self.algorithm_service,
        )
        self.worker_service = WorkerService(self.balancer_repository)
        self.task_service = TaskService(
            repository=self.balancer_repository,
            worker_service=self.worker_service,
            config_service=self.config_service,
            algorithm_service=self.algorithm_service,
            estimator=self.estimator,
        )
        self.stats_service = StatsService(
            repository=self.balancer_repository,
            config_service=self.config_service,
            worker_service=self.worker_service,
        )

    def get_config_service(self) -> ConfigService:
        return self.config_service

    def get_worker_service(self) -> WorkerService:
        return self.worker_service

    def get_task_service(self) -> TaskService:
        return self.task_service

    def get_stats_service(self) -> StatsService:
        return self.stats_service

    def unregister_resources(self) -> None:
        self.estimator.close()
        del self.estimator
        del self.stats_service
        del self.task_service
        del self.worker_service
        del self.config_service
        del self.algorithm_service
        del self.balancer_repository


di = DIContainer()
