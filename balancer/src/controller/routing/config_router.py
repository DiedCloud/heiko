from fastapi import APIRouter, Depends

from src.common.di_container import di
from src.controller.schemas.config import AlgorithmConfig
from src.controller.schemas.mapper import map_algorithm_config, map_algorithm_settings
from src.service.config_service import ConfigService


config_router = APIRouter(prefix="/config", tags=["Balancer config"])


@config_router.get("/algorithm", responses={200: {"model": AlgorithmConfig}})
def get_algorithm(
    config_service: ConfigService = Depends(di.get_config_service),
) -> AlgorithmConfig:
    """Return current balancing algorithm configuration."""
    return map_algorithm_config(config_service.get_algorithm_settings())


@config_router.put("/algorithm", responses={200: {"model": AlgorithmConfig}})
def set_algorithm(
    payload: AlgorithmConfig,
    config_service: ConfigService = Depends(di.get_config_service),
) -> AlgorithmConfig:
    """Change active balancing algorithm and cost-aware warmup settings."""
    return map_algorithm_config(
        config_service.set_algorithm_settings(map_algorithm_settings(payload))
    )
