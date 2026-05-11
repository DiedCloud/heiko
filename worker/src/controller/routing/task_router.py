from fastapi import APIRouter, Depends

from src.common.di_container import di
from src.controller.schemas.mapper import map_queued_task, map_task_result
from src.controller.schemas.task import ExecuteTaskRequest, TaskResultDto
from src.service.worker_service import WorkerService


task_router = APIRouter(prefix="/tasks", tags=["Tasks"])


@task_router.post("/execute", responses={200: {"model": TaskResultDto}})
async def execute_task(
    payload: ExecuteTaskRequest,
    worker_service: WorkerService = Depends(di.get_worker_service),
) -> TaskResultDto:
    """Execute one task payload locally without fetching it from balancer."""
    result = await worker_service.execute_task(map_queued_task(payload.task))
    return map_task_result(result)
