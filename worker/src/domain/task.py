from typing import Any
from uuid import UUID

from pydantic import BaseModel


class QueuedTask(BaseModel):
    task_id: UUID
    worker_id: str
    payload: dict[str, Any]
    features: dict[str, float]
    estimated_duration_seconds: float


class TaskResult(BaseModel):
    output: dict[str, Any]
    duration_seconds: float
    success: bool = True
    error: str | None = None
