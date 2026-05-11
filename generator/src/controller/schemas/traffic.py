from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from src.domain.profile import TrafficProfileName
from src.domain.task import WorkerOperation


class SubmitOnceRequest(BaseModel):
    profile: TrafficProfileName = Field(
        default=TrafficProfileName.MIXED,
        description="Traffic profile used to build the request payload.",
    )
    operation: WorkerOperation | None = Field(
        default=None,
        description="Optional operation override. If omitted, operation is chosen from profile.",
    )


class StartTrafficRequest(BaseModel):
    profile: TrafficProfileName = Field(
        default=TrafficProfileName.MIXED,
        description="Traffic profile used by background generator.",
    )
    rate_per_second: float = Field(gt=0, description="Target request rate sent to balancer.")
    total_requests: int | None = Field(
        default=None,
        ge=1,
        description="Optional total request limit. If omitted, generator runs until stopped.",
    )


class GeneratedTaskDto(BaseModel):
    id: UUID = Field(description="Generated task id.")
    payload: dict[str, Any] = Field(description="Application payload to send through balancer.")
    features: dict[str, float] = Field(description="Synthetic numeric features for estimator tests.")
    estimated_duration_seconds: float | None = Field(
        default=None,
        description="Expected task duration for this generated request.",
    )


class AcceptedTaskDto(BaseModel):
    task_id: UUID = Field(description="Task id accepted by balancer.")
    worker_id: str = Field(description="Worker selected by balancer.")
    status: str = Field(description="Initial task status returned by balancer.")
    estimated_duration_seconds: float = Field(description="Duration estimate returned by balancer.")
    queue_position: int = Field(description="Position in selected worker queue.")


class GeneratorStatsDto(BaseModel):
    generated_tasks: int = Field(description="Number of payloads generated.")
    accepted_tasks: int = Field(description="Number of requests accepted by balancer.")
    failed_requests: int = Field(description="Number of failed HTTP submissions.")
    running: bool = Field(description="Whether background generator is active.")
    active_profile: str | None = Field(default=None, description="Currently running traffic profile.")
    last_error: str | None = Field(default=None, description="Last submission error.")


class ProfilesDto(BaseModel):
    profiles: list[str] = Field(description="Available traffic profile names.")


class OperationsDto(BaseModel):
    operations: list[str] = Field(description="Worker operation names generator can produce.")
