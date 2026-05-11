from src.controller.schemas.traffic import AcceptedTaskDto, GeneratedTaskDto, GeneratorStatsDto
from src.domain.stats import GeneratorStats
from src.domain.task import AcceptedTask, GeneratedTask


def map_generated_task(task: GeneratedTask) -> GeneratedTaskDto:
    return GeneratedTaskDto(
        id=task.id,
        payload=task.payload,
        features=task.features,
        estimated_duration_seconds=task.estimated_duration_seconds,
    )


def map_accepted_task(task: AcceptedTask) -> AcceptedTaskDto:
    return AcceptedTaskDto(
        task_id=task.task_id,
        worker_id=task.worker_id,
        status=task.status,
        estimated_duration_seconds=task.estimated_duration_seconds,
        queue_position=task.queue_position,
    )


def map_stats(stats: GeneratorStats) -> GeneratorStatsDto:
    return GeneratorStatsDto(
        generated_tasks=stats.generated_tasks,
        accepted_tasks=stats.accepted_tasks,
        failed_requests=stats.failed_requests,
        running=stats.running,
        active_profile=stats.active_profile,
        last_error=stats.last_error,
    )
