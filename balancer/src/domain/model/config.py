from pydantic import BaseModel, Field

from src.config import AlgorithmName, WarmupStrategy


class AlgorithmSettings(BaseModel):
    name: AlgorithmName
    cost_aware_warmup_tasks: int = Field(default=0, ge=0)
    cost_aware_warmup_strategy: WarmupStrategy = WarmupStrategy.WEIGHTED_ROUND_ROBIN
