from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from src.common.di_container import di
from src.controller.schemas.mapper import (
    map_queued_task,
    map_task,
    map_task_accepted,
    map_task_create,
)
from src.controller.schemas.task import (
    QueuedTask,
    TaskAccepted,
    TaskCompletion,
    TaskCreate,
    TaskRead,
)
from src.exceptions import (
    NoActiveWorkersError,
    TaskAlreadyCompletedError,
    TaskNotFoundError,
    WorkerNotFoundError,
)
from src.service.task_service import TaskService


task_router = APIRouter(tags=["Tasks"])


@task_router.post(
    "/tasks",
    status_code=status.HTTP_202_ACCEPTED,
    responses={status.HTTP_202_ACCEPTED: {"model": TaskAccepted}},
)
def submit_task(
    payload: TaskCreate,
    task_service: TaskService = Depends(di.get_task_service),
) -> TaskAccepted:
    """Low-level task submission endpoint for experiments and tests."""
    try:
        task, queue_position = task_service.accept_task(map_task_create(payload))
        return map_task_accepted(task, queue_position)
    except NoActiveWorkersError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error


@task_router.get("/tasks/{task_id}", responses={status.HTTP_200_OK: {"model": TaskRead}})
def get_task(
    task_id: UUID,
    task_service: TaskService = Depends(di.get_task_service),
) -> TaskRead:
    """Return task state by id."""
    try:
        return map_task(task_service.get_task(task_id))
    except TaskNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@task_router.post(
    "/workers/{worker_id}/tasks/next",
    responses={status.HTTP_200_OK: {"model": QueuedTask | None}},
)
def pop_next_task(
    worker_id: str,
    wait_timeout_seconds: float = 30.0,
    task_service: TaskService = Depends(di.get_task_service),
) -> QueuedTask | None:
    """Long-poll the next task assigned to worker.

    Workers call this endpoint in a loop. If the queue is empty, balancer waits up to
    `wait_timeout_seconds` instead of forcing the worker to sleep and retry.
    """
    try:
        task = task_service.pop_next_task(worker_id, wait_timeout_seconds)
        return map_queued_task(task) if task is not None else None
    except WorkerNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@task_router.post(
    "/workers/{worker_id}/tasks/{task_id}/complete",
    responses={status.HTTP_200_OK: {"model": TaskRead}},
)
def complete_task(
    worker_id: str,
    task_id: UUID,
    payload: TaskCompletion,
    task_service: TaskService = Depends(di.get_task_service),
) -> TaskRead:
    """Accept completion report from worker and update task and worker statistics."""
    try:
        return map_task(
            task_service.complete_task(
                worker_id=worker_id,
                task_id=task_id,
                actual_duration_seconds=payload.actual_duration_seconds,
                success=payload.success,
                error=payload.error,
            )
        )
    except (WorkerNotFoundError, TaskNotFoundError) as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except TaskAlreadyCompletedError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
