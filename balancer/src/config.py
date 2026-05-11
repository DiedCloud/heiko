from enum import StrEnum

from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AlgorithmName(StrEnum):
    ROUND_ROBIN = "round_robin"
    WEIGHTED_ROUND_ROBIN = "weighted_round_robin"
    LEAST_RESPONSE_TIME = "least_response_time"
    COST_AWARE = "cost_aware"


class WarmupStrategy(StrEnum):
    WEIGHTED_ROUND_ROBIN = "weighted_round_robin"
    OBSERVE_ROUND_ROBIN = "observe_round_robin"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="BALANCER_", env_file=".env")

    host: str = "127.0.0.1"
    port: int = 8000
    reload: bool = False
    algorithm: AlgorithmName = AlgorithmName.ROUND_ROBIN
    default_task_estimate_seconds: float = Field(default=1.0, gt=0)
    estimator_url: AnyHttpUrl | None = None
    estimator_timeout_seconds: float = Field(default=5.0, gt=0)
    cost_aware_warmup_tasks: int = Field(default=0, ge=0)
    cost_aware_warmup_strategy: WarmupStrategy = WarmupStrategy.WEIGHTED_ROUND_ROBIN


settings = Settings()
