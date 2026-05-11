import httpx
from fastapi import APIRouter, Depends, HTTPException, status

from src.common.di_container import di
from src.controller.schemas.mapper import map_accepted_task, map_generated_task, map_stats
from src.controller.schemas.traffic import (
    AcceptedTaskDto,
    GeneratedTaskDto,
    GeneratorStatsDto,
    OperationsDto,
    ProfilesDto,
    StartTrafficRequest,
    SubmitOnceRequest,
)
from src.service.traffic_generator_service import TrafficGeneratorService


traffic_router = APIRouter(tags=["Traffic"])


@traffic_router.get("/healthcheck")
def healthcheck() -> dict[str, str]:
    """Return simple liveness status for Docker healthcheck and monitoring."""
    return {"status": "ok"}


@traffic_router.get("/health")
def health() -> dict[str, str]:
    """Return simple liveness status."""
    return {"status": "ok"}


@traffic_router.get("/profiles", responses={200: {"model": ProfilesDto}})
def profiles(
    generator_service: TrafficGeneratorService = Depends(di.get_traffic_generator_service),
) -> ProfilesDto:
    """List built-in traffic profiles."""
    return ProfilesDto(profiles=generator_service.list_profiles())


@traffic_router.get("/operations", responses={200: {"model": OperationsDto}})
def operations(
    generator_service: TrafficGeneratorService = Depends(di.get_traffic_generator_service),
) -> OperationsDto:
    """List worker operations this generator can create requests for."""
    return OperationsDto(operations=generator_service.list_operations())


@traffic_router.post("/traffic/preview", responses={200: {"model": GeneratedTaskDto}})
def preview_task(
    payload: SubmitOnceRequest,
    generator_service: TrafficGeneratorService = Depends(di.get_traffic_generator_service),
) -> GeneratedTaskDto:
    """Build one request payload without sending it to the balancer."""
    return map_generated_task(generator_service.build_task(payload.profile, payload.operation))


@traffic_router.post(
    "/traffic/once",
    status_code=status.HTTP_202_ACCEPTED,
    responses={status.HTTP_202_ACCEPTED: {"model": AcceptedTaskDto}},
)
async def submit_once(
    payload: SubmitOnceRequest,
    generator_service: TrafficGeneratorService = Depends(di.get_traffic_generator_service),
) -> AcceptedTaskDto:
    """Generate and submit one application request to the balancer."""
    try:
        return map_accepted_task(
            await generator_service.submit_once(payload.profile, payload.operation)
        )
    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=error.response.status_code,
            detail=error.response.text,
        ) from error
    except httpx.HTTPError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(error),
        ) from error


@traffic_router.post("/traffic/start", status_code=status.HTTP_202_ACCEPTED)
async def start_traffic(
    payload: StartTrafficRequest,
    generator_service: TrafficGeneratorService = Depends(di.get_traffic_generator_service),
) -> dict[str, str]:
    """Start background traffic generation at the requested rate."""
    generator_service.start(
        profile=payload.profile,
        rate_per_second=payload.rate_per_second,
        total_requests=payload.total_requests,
    )
    return {"status": "started"}


@traffic_router.post("/traffic/stop", status_code=status.HTTP_202_ACCEPTED)
async def stop_traffic(
    generator_service: TrafficGeneratorService = Depends(di.get_traffic_generator_service),
) -> dict[str, str]:
    """Stop background traffic generation."""
    await generator_service.stop()
    return {"status": "stopped"}


@traffic_router.get("/stats", responses={200: {"model": GeneratorStatsDto}})
def stats(
    generator_service: TrafficGeneratorService = Depends(di.get_traffic_generator_service),
) -> GeneratorStatsDto:
    """Return generator counters and current background run state."""
    return map_stats(generator_service.get_stats())
