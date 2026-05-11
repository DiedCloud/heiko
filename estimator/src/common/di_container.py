from src.common.singleton import SingletonMeta
from src.config import Settings
from src.domain.estimator import KNearestTaskEstimator


class DIContainer(metaclass=SingletonMeta):
    estimator: KNearestTaskEstimator

    def register_resources(self, settings: Settings) -> None:
        self.estimator = KNearestTaskEstimator(
            default_task_estimate_seconds=settings.default_task_estimate_seconds,
            history_size=settings.history_size,
            k_neighbors=settings.k_neighbors,
            polynomial_degree=settings.polynomial_degree,
        )

    def get_estimator(self) -> KNearestTaskEstimator:
        return self.estimator

    def unregister_resources(self) -> None:
        del self.estimator


di = DIContainer()
