from fastapi import APIRouter, Depends

from src.common.di_container import di
from src.controller.schemas.mapper import map_poll_once_result, map_worker_stats
from src.controller.schemas.worker import OperationsDto, PollOnceResultDto, WorkerStatsDto
from src.service.worker_service import WorkerService


worker_router = APIRouter(tags=["Worker"])


@worker_router.get("/healthcheck")
def healthcheck() -> dict[str, str]:
    """Return simple liveness status for Docker healthcheck and monitoring."""
    return {"status": "ok"}


@worker_router.get("/health")
def health() -> dict[str, str]:
    """Return simple liveness status."""
    return {"status": "ok"}


@worker_router.get("/stats", responses={200: {"model": WorkerStatsDto}})
def stats(
    worker_service: WorkerService = Depends(di.get_worker_service),
) -> WorkerStatsDto:
    """Return local worker runtime statistics."""
    return map_worker_stats(worker_service.get_stats())


@worker_router.get("/operations", responses={200: {"model": OperationsDto}})
def operations(
    worker_service: WorkerService = Depends(di.get_worker_service),
) -> OperationsDto:
    """List operation names supported by worker executor."""
    return OperationsDto(operations=worker_service.list_operations())


@worker_router.post("/register", status_code=202)
async def register(
    worker_service: WorkerService = Depends(di.get_worker_service),
) -> dict[str, str]:
    """Register this worker and its supported routes in the balancer."""
    await worker_service.register()
    return {"status": "registered"}


@worker_router.post("/poll/start", status_code=202)
def start_polling(
    worker_service: WorkerService = Depends(di.get_worker_service),
) -> dict[str, str]:
    """Start background long-poll loop for receiving tasks from balancer."""
    worker_service.start_polling()
    return {"status": "polling"}


@worker_router.post("/poll/stop", status_code=202)
async def stop_polling(
    worker_service: WorkerService = Depends(di.get_worker_service),
) -> dict[str, str]:
    """Stop background long-poll loop."""
    await worker_service.stop_polling()
    return {"status": "stopped"}


@worker_router.post("/poll/once", responses={200: {"model": PollOnceResultDto}})
async def poll_once(
    worker_service: WorkerService = Depends(di.get_worker_service),
) -> PollOnceResultDto:
    """Fetch and execute at most one task from the balancer."""
    task = await worker_service.execute_once()
    return map_poll_once_result(str(task.task_id) if task is not None else None)
