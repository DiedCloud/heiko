from src.config import AlgorithmName, WarmupStrategy
from src.service.algorithm_service import AlgorithmService
from src.domain.model.config import AlgorithmSettings


class ConfigService:
    def __init__(
        self,
        algorithm: AlgorithmName,
        cost_aware_warmup_tasks: int,
        cost_aware_warmup_strategy: WarmupStrategy,
        algorithm_service: AlgorithmService,
    ) -> None:
        self.algorithm_service = algorithm_service
        self.algorithm_settings = AlgorithmSettings(
            name=algorithm,
            cost_aware_warmup_tasks=cost_aware_warmup_tasks,
            cost_aware_warmup_strategy=cost_aware_warmup_strategy,
        )
        self.algorithm_service.configure_cost_aware(
            cost_aware_warmup_tasks,
            cost_aware_warmup_strategy,
        )

    def list_algorithms(self) -> list[str]:
        return self.algorithm_service.list_algorithms()

    def get_algorithm_settings(self) -> AlgorithmSettings:
        """Return current algorithm settings."""
        return self.algorithm_settings.model_copy()

    def set_algorithm_settings(self, settings: AlgorithmSettings) -> AlgorithmSettings:
        """Apply algorithm settings and update cost-aware warmup strategy."""
        self.algorithm_settings = settings
        self.algorithm_service.configure_cost_aware(
            settings.cost_aware_warmup_tasks,
            settings.cost_aware_warmup_strategy,
        )
        return self.get_algorithm_settings()
