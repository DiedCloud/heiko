from datetime import UTC, datetime
from enum import StrEnum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class TaskStatus(StrEnum):
    QUEUED = "queued"
    DISPATCHED = "dispatched"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskInput(BaseModel):
    id: UUID
    payload: dict[str, Any] = Field(default_factory=dict)
    features: dict[str, float] = Field(default_factory=dict)
    estimated_duration_seconds: float | None = Field(default=None, gt=0)
    route_path: str | None = None
    route_method: str | None = None


class Task(BaseModel):
    id: UUID
    payload: dict[str, Any]
    features: dict[str, float]
    status: TaskStatus
    selected_worker_id: str
    estimated_duration_seconds: float
    created_at: datetime
    queued_at: datetime
    dispatched_at: datetime | None = None
    completed_at: datetime | None = None
    actual_duration_seconds: float | None = None
    success: bool | None = None
    error: str | None = None


def create_queued_task(
    task_input: TaskInput,
    worker_id: str,
    estimated_duration_seconds: float,
) -> Task:
    now = datetime.now(UTC)
    return Task(
        id=task_input.id,
        payload=task_input.payload,
        features=task_input.features,
        status=TaskStatus.QUEUED,
        selected_worker_id=worker_id,
        estimated_duration_seconds=estimated_duration_seconds,
        created_at=now,
        queued_at=now,
    )
