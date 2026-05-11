from pydantic import BaseModel

from src.domain.model.config import AlgorithmSettings
from src.domain.model.worker import Worker


class BalancerStats(BaseModel):
    algorithm: AlgorithmSettings
    accepted_tasks: int
    dispatched_tasks: int
    completed_tasks: int
    failed_tasks: int
    total_actual_duration_seconds: float
    total_actual_cost: float
    avg_response_time_seconds: float | None
    workers: list[Worker]
