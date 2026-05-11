from datetime import UTC, datetime
from uuid import UUID

from src.exceptions import (
    NoActiveWorkersError,
    TaskAlreadyCompletedError,
    TaskNotFoundError,
    WorkerNotFoundError,
)
from src.domain.algorithm import SelectionContext
from src.domain.estimator import DurationEstimator
from src.domain.model.task import Task, TaskInput, TaskStatus, create_queued_task
from src.domain.model.worker import Worker
from src.domain.task_vectorization import vectorize_task_for_workers
from src.integration.repository.balancer_repository import BalancerRepository
from src.service.algorithm_service import AlgorithmService
from src.service.config_service import ConfigService
from src.service.worker_service import WorkerService


class TaskService:
    def __init__(
        self,
        repository: BalancerRepository,
        worker_service: WorkerService,
        config_service: ConfigService,
        algorithm_service: AlgorithmService,
        estimator: DurationEstimator,
    ) -> None:
        self.repository = repository
        self.worker_service = worker_service
        self.config_service = config_service
        self.algorithm_service = algorithm_service
        self.estimator = estimator

    def accept_task(self, task_input: TaskInput) -> tuple[Task, int]:
        """Choose an eligible worker and enqueue task into that worker queue."""
        workers = self._list_candidate_workers(task_input)
        if not workers:
            raise NoActiveWorkersError("no active workers are registered")

        worker_ids = [worker.id for worker in workers]
        worker_vectors = vectorize_task_for_workers(task_input, worker_ids)
        predicted_seconds_by_worker = self.estimator.predict_for_workers(
            worker_vectors,
            task_input.estimated_duration_seconds or 0.0,
        )
        algorithm_settings = self.config_service.get_algorithm_settings()
        worker_id = self.algorithm_service.select_worker(
            algorithm_settings.name,
            SelectionContext(
                workers=[worker.model_copy() for worker in workers],
                task=task_input,
                estimated_duration_by_worker=predicted_seconds_by_worker,
                accepted_tasks=self.repository.accepted_tasks,
            ),
        )
        estimated_seconds = predicted_seconds_by_worker[worker_id]
        worker = self.worker_service.get_worker_or_raise(worker_id)
        task = create_queued_task(task_input, worker_id, estimated_seconds)
        queue_position = self.repository.add_task(task_input, task, worker_vectors[worker_id])
        worker.queued_tasks += 1
        worker.queued_estimated_seconds += estimated_seconds
        return task.model_copy(), queue_position

    def pop_next_task(self, worker_id: str, wait_timeout_seconds: float = 0.0) -> Task | None:
        """Return next queued task for worker, optionally waiting for one to appear."""
        worker = self.worker_service.get_worker_or_raise(worker_id)
        worker.last_seen_at = datetime.now(UTC)
        task = self.repository.pop_worker_task(worker_id, wait_timeout_seconds)
        if task is None:
            return None

        task.status = TaskStatus.DISPATCHED
        worker.queued_tasks -= 1
        worker.queued_estimated_seconds = max(
            0.0,
            worker.queued_estimated_seconds - task.estimated_duration_seconds,
        )
        worker.dispatched_tasks += 1
        return task.model_copy()

    def complete_task(
        self,
        worker_id: str,
        task_id: UUID,
        actual_duration_seconds: float,
        success: bool,
        error: str | None,
    ) -> Task:
        """Mark task as completed or failed and update worker response-time statistics."""
        worker = self.worker_service.get_worker_or_raise(worker_id)
        task = self.get_task_or_raise(task_id)
        if task.selected_worker_id != worker_id:
            raise WorkerNotFoundError(f"task {task_id} was not assigned to worker {worker_id}")
        if task.status in {TaskStatus.COMPLETED, TaskStatus.FAILED}:
            raise TaskAlreadyCompletedError(f"task {task_id} is already finished")

        task_vector = self.repository.get_task_vector(task_id)
        if task_vector is None:
            raise TaskNotFoundError(f"task {task_id} vector snapshot is not found")

        now = datetime.now(UTC)
        task.completed_at = now
        task.actual_duration_seconds = actual_duration_seconds
        task.success = success
        task.error = error
        worker.last_seen_at = now
        self._record_execution_stats(worker, actual_duration_seconds)
        self.estimator.observe(task_vector, actual_duration_seconds)

        if success:
            task.status = TaskStatus.COMPLETED
            worker.completed_tasks += 1
            self.repository.completed_tasks += 1
        else:
            task.status = TaskStatus.FAILED
            worker.failed_tasks += 1
            self.repository.failed_tasks += 1

        return task.model_copy()

    def get_task(self, task_id: UUID) -> Task:
        """Return a copy of task state by id."""
        return self.get_task_or_raise(task_id).model_copy()

    def get_task_or_raise(self, task_id: UUID) -> Task:
        task = self.repository.get_task(task_id)
        if task is None:
            raise TaskNotFoundError(f"task {task_id} is not found")
        return task

    def _record_execution_stats(
        self,
        worker: Worker,
        actual_duration_seconds: float,
    ) -> None:
        worker.total_actual_duration_seconds += actual_duration_seconds
        worker.total_actual_cost += worker.cost_rate * actual_duration_seconds
        self.repository.total_actual_duration_seconds += actual_duration_seconds
        self.repository.total_actual_cost += worker.cost_rate * actual_duration_seconds

        finished_tasks = worker.completed_tasks + worker.failed_tasks + 1
        worker.avg_response_time_seconds = worker.total_actual_duration_seconds / finished_tasks

    def _list_candidate_workers(self, task_input: TaskInput) -> list[Worker]:
        active_workers = self.repository.list_active_workers()
        if task_input.route_path is None or task_input.route_method is None:
            return active_workers

        route_method = task_input.route_method.upper()
        return [
            worker
            for worker in active_workers
            if any(
                route.public_path == task_input.route_path and route_method in route.methods
                for route in worker.routes
            )
        ]
