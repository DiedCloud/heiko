from dataclasses import dataclass, field

from src.config import AlgorithmName, WarmupStrategy
from src.domain.model.task import TaskInput
from src.domain.model.worker import Worker


@dataclass(slots=True)
class SelectionContext:
    workers: list[Worker]
    task: TaskInput
    estimated_duration_by_worker: dict[str, float]
    accepted_tasks: int


class BalancingAlgorithm:
    name: AlgorithmName

    def select_worker(self, context: SelectionContext) -> str:
        raise NotImplementedError


@dataclass
class RoundRobin(BalancingAlgorithm):
    name: AlgorithmName = AlgorithmName.ROUND_ROBIN
    _cursor: int = 0

    def select_worker(self, context: SelectionContext) -> str:
        worker = context.workers[self._cursor % len(context.workers)]
        self._cursor += 1
        return worker.id


@dataclass
class WeightedRoundRobin(BalancingAlgorithm):
    name: AlgorithmName = AlgorithmName.WEIGHTED_ROUND_ROBIN
    _worker_order: tuple[tuple[str, int], ...] = ()
    _sequence: list[str] = field(default_factory=list)
    _cursor: int = 0

    def select_worker(self, context: SelectionContext) -> str:
        order = tuple((worker.id, worker.weight) for worker in context.workers)
        if order != self._worker_order:
            self._worker_order = order
            self._sequence = [
                worker_id
                for worker_id, weight in self._worker_order
                for _ in range(max(weight, 1))
            ]
            self._cursor = 0

        worker_id = self._sequence[self._cursor % len(self._sequence)]
        self._cursor += 1
        return worker_id


class LeastResponseTime(BalancingAlgorithm):
    name = AlgorithmName.LEAST_RESPONSE_TIME

    def select_worker(self, context: SelectionContext) -> str:
        def score(worker: Worker) -> tuple[float, int, str]:
            response_time = worker.avg_response_time_seconds
            return (
                response_time if response_time is not None else 0.0,
                worker.queued_tasks,
                worker.id,
            )

        return min(context.workers, key=score).id


@dataclass
class CostAware(BalancingAlgorithm):
    warmup_tasks: int = 0
    warmup_strategy: WarmupStrategy = WarmupStrategy.WEIGHTED_ROUND_ROBIN
    name: AlgorithmName = AlgorithmName.COST_AWARE
    _fallback_rr: RoundRobin = field(default_factory=RoundRobin)
    _fallback_wrr: WeightedRoundRobin = field(default_factory=WeightedRoundRobin)

    def select_worker(self, context: SelectionContext) -> str:
        if context.accepted_tasks < self.warmup_tasks:
            match self.warmup_strategy:
                case WarmupStrategy.WEIGHTED_ROUND_ROBIN:
                    return self._fallback_wrr.select_worker(context)
                case WarmupStrategy.OBSERVE_ROUND_ROBIN:
                    return self._fallback_rr.select_worker(context)

        def score(worker: Worker) -> tuple[float, int, str]:
            predicted_seconds = context.estimated_duration_by_worker[worker.id]
            queue_after_assignment = worker.queued_estimated_seconds + predicted_seconds
            return worker.cost_rate * queue_after_assignment, worker.queued_tasks, worker.id

        return min(context.workers, key=score).id
