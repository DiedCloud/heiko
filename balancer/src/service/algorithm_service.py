from src.config import AlgorithmName, WarmupStrategy
from src.domain.algorithm import (
    BalancingAlgorithm,
    CostAware,
    LeastResponseTime,
    RoundRobin,
    SelectionContext,
    WeightedRoundRobin,
)


class AlgorithmService:
    def __init__(self) -> None:
        self._rr = RoundRobin()
        self._wrr = WeightedRoundRobin()
        self._lrt = LeastResponseTime()
        self._cost_aware = CostAware()
        self._algorithms: dict[AlgorithmName, BalancingAlgorithm] = {
            AlgorithmName.ROUND_ROBIN: self._rr,
            AlgorithmName.WEIGHTED_ROUND_ROBIN: self._wrr,
            AlgorithmName.LEAST_RESPONSE_TIME: self._lrt,
            AlgorithmName.COST_AWARE: self._cost_aware,
        }

    @staticmethod
    def list_algorithms() -> list[str]:
        return [algorithm.value for algorithm in AlgorithmName]

    def configure_cost_aware(self, warmup_tasks: int, warmup_strategy: WarmupStrategy) -> None:
        self._cost_aware.warmup_tasks = warmup_tasks
        self._cost_aware.warmup_strategy = warmup_strategy

    def select_worker(self, algorithm: AlgorithmName, context: SelectionContext) -> str:
        return self._algorithms[algorithm].select_worker(context)
