from fastapi import APIRouter, Depends, status

from src.common.di_container import di
from src.controller.schemas.mapper import map_stats
from src.controller.schemas.stats import BalancerStats
from src.service.config_service import ConfigService
from src.service.stats_service import StatsService


health_router = APIRouter(tags=["Service"])


@health_router.get("/healthcheck")
def healthcheck() -> dict[str, str]:
    """Return simple liveness status for Docker healthcheck and monitoring."""
    return {"status": "ok"}


@health_router.get("/health")
def health() -> dict[str, str]:
    """Return simple liveness status."""
    return {"status": "ok"}


@health_router.get("/algorithms")
def list_algorithms(
    config_service: ConfigService = Depends(di.get_config_service),
) -> dict[str, list[str]]:
    """List supported balancing algorithms."""
    return {"algorithms": config_service.list_algorithms()}


@health_router.get("/stats", responses={status.HTTP_200_OK: {"model": BalancerStats}})
def stats(
    stats_service: StatsService = Depends(di.get_stats_service),
) -> BalancerStats:
    """Return aggregate balancer, queue, and worker statistics."""
    return map_stats(stats_service.get_stats())
