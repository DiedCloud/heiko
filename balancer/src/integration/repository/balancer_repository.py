from collections import deque
from datetime import UTC, datetime
from threading import Condition
from uuid import UUID

from src.domain.model.task import Task, TaskInput
from src.domain.model.worker import Worker


class BalancerRepository:
    def __init__(self) -> None:
        self.workers: dict[str, Worker] = {}
        self.tasks: dict[UUID, Task] = {}
        self.task_inputs: dict[UUID, TaskInput] = {}
        self.task_vectors: dict[UUID, dict[str, float]] = {}
        self.queues: dict[str, deque[UUID]] = {}
        self.accepted_tasks = 0
        self.dispatched_tasks = 0
        self.completed_tasks = 0
        self.failed_tasks = 0
        self.total_actual_duration_seconds = 0.0
        self.total_actual_cost = 0.0
        self._queue_condition = Condition()

    def add_worker(self, worker: Worker) -> Worker:
        self.workers[worker.id] = worker
        self.queues.setdefault(worker.id, deque())
        return worker

    def get_worker(self, worker_id: str) -> Worker | None:
        return self.workers.get(worker_id)

    def list_workers(self) -> list[Worker]:
        return list(self.workers.values())

    def list_active_workers(self) -> list[Worker]:
        return [worker for worker in self.workers.values() if worker.active]

    def add_task(
        self,
        task_input: TaskInput,
        task: Task,
        selected_vector: dict[str, float],
    ) -> int:
        with self._queue_condition:
            self.tasks[task.id] = task
            self.task_inputs[task.id] = task_input
            self.task_vectors[task.id] = selected_vector
            self.queues[task.selected_worker_id].append(task.id)
            self.accepted_tasks += 1
            queue_position = len(self.queues[task.selected_worker_id])
            self._queue_condition.notify_all()
            return queue_position

    def get_task(self, task_id: UUID) -> Task | None:
        return self.tasks.get(task_id)

    def get_task_input(self, task_id: UUID) -> TaskInput | None:
        return self.task_inputs.get(task_id)

    def get_task_vector(self, task_id: UUID) -> dict[str, float] | None:
        return self.task_vectors.get(task_id)

    def pop_worker_task(self, worker_id: str, wait_timeout_seconds: float = 0.0) -> Task | None:
        with self._queue_condition:
            queue = self.queues[worker_id]
            if not queue and wait_timeout_seconds > 0:
                self._queue_condition.wait_for(lambda: bool(queue), timeout=wait_timeout_seconds)
            if not queue:
                return None

            task = self.tasks[queue.popleft()]
            task.dispatched_at = datetime.now(UTC)
            self.dispatched_tasks += 1
            return task
