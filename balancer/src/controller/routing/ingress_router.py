from collections.abc import Callable
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, status

from src.common.di_container import di
from src.controller.schemas.mapper import map_task_accepted
from src.controller.schemas.task import TaskAccepted
from src.domain.model.task import TaskInput
from src.domain.model.worker import WorkerRoute
from src.exceptions import NoActiveWorkersError
from src.service.task_service import TaskService
from src.service.worker_service import WorkerService


ingress_router = APIRouter(tags=["Registered application API"])


def rebuild_dynamic_ingress_routes(app: FastAPI, worker_service: WorkerService) -> None:
    """Rebuild application API routes from worker route registrations."""
    app.router.routes[:] = [
        route
        for route in app.router.routes
        if not _is_dynamic_ingress_route(route)
    ]

    seen_routes: set[tuple[str, tuple[str, ...]]] = set()
    for worker in worker_service.list_workers():
        if not worker.active:
            continue
        for route in worker.routes:
            key = (route.public_path, tuple(sorted(route.methods)))
            if key in seen_routes:
                continue
            seen_routes.add(key)
            app.add_api_route(
                route.public_path,
                _build_dynamic_endpoint(route),
                methods=route.methods,
                name=f"dynamic_ingress:{route.public_path}:{','.join(route.methods)}",
                tags=["Registered application API"],
                status_code=status.HTTP_202_ACCEPTED,
                response_model=TaskAccepted,
                description=route.description,
            )

    app.openapi_schema = None


def _build_dynamic_endpoint(route: WorkerRoute) -> Callable[..., Any]:
    async def dynamic_endpoint(
        request: Request,
        task_service: TaskService = Depends(di.get_task_service),
    ) -> TaskAccepted:
        """Accept application request and enqueue it as a worker task."""
        payload = await _request_payload(request)
        payload["operation"] = route.operation
        task_input = TaskInput(
            id=uuid4(),
            payload=payload,
            features=_request_features(payload),
            estimated_duration_seconds=route.estimated_duration_seconds,
            route_path=route.public_path,
            route_method=request.method,
        )
        try:
            task, queue_position = task_service.accept_task(task_input)
            return map_task_accepted(task, queue_position)
        except NoActiveWorkersError as error:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error

    return dynamic_endpoint


def _is_dynamic_ingress_route(route: Any) -> bool:
    route_name = getattr(route, "name", None)
    return isinstance(route_name, str) and route_name.startswith("dynamic_ingress:")


async def _request_payload(request: Request) -> dict[str, Any]:
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        body = await request.json()
        if isinstance(body, dict):
            return dict(body)
        return {"body": body}

    body = await request.body()
    if not body:
        return {}
    return {"body": body.decode("utf-8", errors="replace")}


def _request_features(payload: dict[str, Any]) -> dict[str, float]:
    return {"payload_keys": float(len(payload))}
