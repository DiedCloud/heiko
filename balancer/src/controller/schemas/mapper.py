from src.controller.schemas.config import AlgorithmConfig
from src.controller.schemas.stats import BalancerStats as BalancerStatsDto
from src.controller.schemas.task import QueuedTask, TaskAccepted, TaskCreate, TaskRead
from src.controller.schemas.worker import WorkerCreate, WorkerRead, WorkerRouteRead
from src.domain.model.config import AlgorithmSettings
from src.domain.model.stats import BalancerStats
from src.domain.model.task import Task, TaskInput
from src.domain.model.worker import Worker, WorkerRoute


def map_worker_create(payload: WorkerCreate) -> Worker:
    return Worker(
        id=payload.id,
        endpoint_url=payload.endpoint_url,
        weight=payload.weight,
        cost_rate=payload.cost_rate,
        routes=[
            WorkerRoute(
                public_path=route.public_path,
                methods=[method.upper() for method in route.methods],
                operation=route.operation,
                estimated_duration_seconds=route.estimated_duration_seconds,
                description=route.description,
            )
            for route in payload.routes
        ],
    )


def map_worker(worker: Worker) -> WorkerRead:
    return WorkerRead(
        id=worker.id,
        endpoint_url=worker.endpoint_url,
        weight=worker.weight,
        cost_rate=worker.cost_rate,
        routes=[
            WorkerRouteRead(
                public_path=route.public_path,
                methods=route.methods,
                operation=route.operation,
                estimated_duration_seconds=route.estimated_duration_seconds,
                description=route.description,
            )
            for route in worker.routes
        ],
        active=worker.active,
        queued_tasks=worker.queued_tasks,
        queued_estimated_seconds=worker.queued_estimated_seconds,
        dispatched_tasks=worker.dispatched_tasks,
        completed_tasks=worker.completed_tasks,
        failed_tasks=worker.failed_tasks,
        total_actual_duration_seconds=worker.total_actual_duration_seconds,
        total_actual_cost=worker.total_actual_cost,
        avg_response_time_seconds=worker.avg_response_time_seconds,
    )


def map_task_create(payload: TaskCreate) -> TaskInput:
    return TaskInput(
        id=payload.id,
        payload=payload.payload,
        features=payload.features,
        estimated_duration_seconds=payload.estimated_duration_seconds,
    )


def map_task(task: Task) -> TaskRead:
    return TaskRead(
        id=task.id,
        payload=task.payload,
        features=task.features,
        status=task.status,
        selected_worker_id=task.selected_worker_id,
        estimated_duration_seconds=task.estimated_duration_seconds,
        actual_duration_seconds=task.actual_duration_seconds,
        success=task.success,
        error=task.error,
    )


def map_task_accepted(task: Task, queue_position: int) -> TaskAccepted:
    return TaskAccepted(
        task_id=task.id,
        worker_id=task.selected_worker_id,
        status=task.status,
        estimated_duration_seconds=task.estimated_duration_seconds,
        queue_position=queue_position,
    )


def map_queued_task(task: Task) -> QueuedTask:
    return QueuedTask(
        task_id=task.id,
        worker_id=task.selected_worker_id,
        payload=task.payload,
        features=task.features,
        estimated_duration_seconds=task.estimated_duration_seconds,
    )


def map_algorithm_config(settings: AlgorithmSettings) -> AlgorithmConfig:
    return AlgorithmConfig(
        name=settings.name,
        cost_aware_warmup_tasks=settings.cost_aware_warmup_tasks,
        cost_aware_warmup_strategy=settings.cost_aware_warmup_strategy,
    )


def map_algorithm_settings(payload: AlgorithmConfig) -> AlgorithmSettings:
    return AlgorithmSettings(
        name=payload.name,
        cost_aware_warmup_tasks=payload.cost_aware_warmup_tasks,
        cost_aware_warmup_strategy=payload.cost_aware_warmup_strategy,
    )


def map_stats(stats: BalancerStats) -> BalancerStatsDto:
    return BalancerStatsDto(
        algorithm=map_algorithm_config(stats.algorithm),
        accepted_tasks=stats.accepted_tasks,
        dispatched_tasks=stats.dispatched_tasks,
        completed_tasks=stats.completed_tasks,
        failed_tasks=stats.failed_tasks,
        total_actual_duration_seconds=stats.total_actual_duration_seconds,
        total_actual_cost=stats.total_actual_cost,
        avg_response_time_seconds=stats.avg_response_time_seconds,
        workers=[map_worker(worker) for worker in stats.workers],
    )
