from src.controller.schemas.task import QueuedTaskDto, TaskResultDto
from src.controller.schemas.worker import PollOnceResultDto, WorkerStatsDto
from src.domain.task import QueuedTask, TaskResult
from src.domain.worker import WorkerRuntimeStats


def map_queued_task(payload: QueuedTaskDto) -> QueuedTask:
    return QueuedTask(
        task_id=payload.task_id,
        worker_id=payload.worker_id,
        payload=payload.payload,
        features=payload.features,
        estimated_duration_seconds=payload.estimated_duration_seconds,
    )


def map_task_result(result: TaskResult) -> TaskResultDto:
    return TaskResultDto(
        output=result.output,
        duration_seconds=result.duration_seconds,
        success=result.success,
        error=result.error,
    )


def map_worker_stats(stats: WorkerRuntimeStats) -> WorkerStatsDto:
    return WorkerStatsDto(
        worker_id=stats.worker_id,
        processed_tasks=stats.processed_tasks,
        failed_tasks=stats.failed_tasks,
        last_task_id=stats.last_task_id,
        last_error=stats.last_error,
        started_at=stats.started_at,
        registered=stats.registered,
        polling=stats.polling,
    )


def map_poll_once_result(task_id: str | None) -> PollOnceResultDto:
    return PollOnceResultDto(task_id=task_id, executed=task_id is not None)
