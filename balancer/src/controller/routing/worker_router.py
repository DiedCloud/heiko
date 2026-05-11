from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from src.common.di_container import di
from src.controller.schemas.mapper import map_worker, map_worker_create
from src.controller.routing.ingress_router import rebuild_dynamic_ingress_routes
from src.controller.schemas.worker import WorkerCreate, WorkerPatch, WorkerRead
from src.exceptions import WorkerNotFoundError
from src.service.worker_service import WorkerService


worker_router = APIRouter(prefix="/workers", tags=["Workers"])


@worker_router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    responses={status.HTTP_201_CREATED: {"model": WorkerRead}},
)
def register_worker(
    payload: WorkerCreate,
    request: Request,
    worker_service: WorkerService = Depends(di.get_worker_service),
) -> WorkerRead:
    """Register or refresh a worker and publish its application routes in balancer."""
    worker = worker_service.register_worker(map_worker_create(payload))
    rebuild_dynamic_ingress_routes(request.app, worker_service)
    return map_worker(worker)


@worker_router.get("", responses={status.HTTP_200_OK: {"model": list[WorkerRead]}})
def list_workers(
    worker_service: WorkerService = Depends(di.get_worker_service),
) -> list[WorkerRead]:
    """Return all known workers with queues, metrics, and registered routes."""
    return [map_worker(worker) for worker in worker_service.list_workers()]


@worker_router.get("/{worker_id}", responses={status.HTTP_200_OK: {"model": WorkerRead}})
def get_worker(
    worker_id: str,
    worker_service: WorkerService = Depends(di.get_worker_service),
) -> WorkerRead:
    """Return one worker by id."""
    try:
        return map_worker(worker_service.get_worker(worker_id))
    except WorkerNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@worker_router.patch("/{worker_id}", responses={status.HTTP_200_OK: {"model": WorkerRead}})
def patch_worker(
    worker_id: str,
    payload: WorkerPatch,
    worker_service: WorkerService = Depends(di.get_worker_service),
) -> WorkerRead:
    """Patch worker metadata such as weight, cost rate, active flag, or endpoint URL."""
    try:
        return map_worker(
            worker_service.patch_worker(
                worker_id=worker_id,
                **payload.model_dump(exclude_unset=True),
            )
        )
    except WorkerNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@worker_router.delete("/{worker_id}", responses={status.HTTP_204_NO_CONTENT: {"model": None}})
def delete_worker(
    worker_id: str,
    request: Request,
    worker_service: WorkerService = Depends(di.get_worker_service),
) -> Response:
    """Deactivate worker and remove its exclusive dynamic routes from application API."""
    try:
        worker_service.delete_worker(worker_id)
        rebuild_dynamic_ingress_routes(request.app, worker_service)
    except WorkerNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    return Response(status_code=status.HTTP_204_NO_CONTENT)
