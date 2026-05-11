from datetime import UTC, datetime

from pydantic import AnyHttpUrl, BaseModel, Field


class WorkerRoute(BaseModel):
    public_path: str
    methods: list[str] = Field(default_factory=lambda: ["POST"])
    operation: str
    estimated_duration_seconds: float | None = Field(default=None, gt=0)
    description: str | None = None


class Worker(BaseModel):
    id: str
    endpoint_url: AnyHttpUrl | None = None
    weight: int = Field(ge=1)
    cost_rate: float = Field(gt=0)
    routes: list[WorkerRoute] = Field(default_factory=list)
    active: bool = True
    queued_tasks: int = 0
    queued_estimated_seconds: float = 0.0
    dispatched_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    total_actual_duration_seconds: float = 0.0
    total_actual_cost: float = 0.0
    avg_response_time_seconds: float | None = None
    last_seen_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
