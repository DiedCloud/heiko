from pydantic import BaseModel, Field

from src.config import AlgorithmName, WarmupStrategy


class AlgorithmConfig(BaseModel):
    name: AlgorithmName = Field(description="Active balancing algorithm.")
    cost_aware_warmup_tasks: int = Field(
        default=0,
        ge=0,
        description="Number of first tasks routed by warmup strategy for cost-aware mode.",
    )
    cost_aware_warmup_strategy: WarmupStrategy = Field(
        default=WarmupStrategy.WEIGHTED_ROUND_ROBIN,
        description="Fallback routing strategy while cost-aware mode warms up.",
    )
