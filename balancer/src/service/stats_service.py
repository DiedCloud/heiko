from src.domain.model.stats import BalancerStats
from src.integration.repository.balancer_repository import BalancerRepository
from src.service.config_service import ConfigService
from src.service.worker_service import WorkerService


class StatsService:
    def __init__(
        self,
        repository: BalancerRepository,
        config_service: ConfigService,
        worker_service: WorkerService,
    ) -> None:
        self.repository = repository
        self.config_service = config_service
        self.worker_service = worker_service

    def get_stats(self) -> BalancerStats:
        """Build a snapshot of balancer counters and worker states."""
        finished_tasks = self.repository.completed_tasks + self.repository.failed_tasks
        return BalancerStats(
            algorithm=self.config_service.get_algorithm_settings(),
            accepted_tasks=self.repository.accepted_tasks,
            dispatched_tasks=self.repository.dispatched_tasks,
            completed_tasks=self.repository.completed_tasks,
            failed_tasks=self.repository.failed_tasks,
            total_actual_duration_seconds=self.repository.total_actual_duration_seconds,
            total_actual_cost=self.repository.total_actual_cost,
            avg_response_time_seconds=(
                self.repository.total_actual_duration_seconds / finished_tasks
                if finished_tasks > 0
                else None
            ),
            workers=self.worker_service.list_workers(),
        )
