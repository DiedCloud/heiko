from pydantic import BaseModel, Field

from src.controller.schemas.config import AlgorithmConfig
from src.controller.schemas.worker import WorkerRead


class BalancerStats(BaseModel):
    algorithm: AlgorithmConfig = Field(description="Current algorithm configuration.")
    accepted_tasks: int = Field(description="Total tasks accepted into queues.")
    dispatched_tasks: int = Field(description="Total tasks pulled by workers.")
    completed_tasks: int = Field(description="Total successfully completed tasks.")
    failed_tasks: int = Field(description="Total failed tasks.")
    total_actual_duration_seconds: float = Field(
        description="Total observed execution time for completed and failed tasks.",
    )
    total_actual_cost: float = Field(
        description="Total actual external cost: sum(worker cost rate * actual duration).",
    )
    avg_response_time_seconds: float | None = Field(
        default=None,
        description="Arithmetic mean observed response time for completed and failed tasks.",
    )
    workers: list[WorkerRead] = Field(description="Current worker states.")
