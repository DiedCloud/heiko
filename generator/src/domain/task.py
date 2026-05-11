from enum import StrEnum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class WorkerOperation(StrEnum):
    ECHO = "echo"
    SUM = "sum"
    SLEEP = "sleep"
    HASH = "hash"


class GeneratedTask(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    payload: dict[str, Any]
    features: dict[str, float] = Field(default_factory=dict)
    estimated_duration_seconds: float | None = Field(default=None, gt=0)


class AcceptedTask(BaseModel):
    task_id: UUID
    worker_id: str
    status: str
    estimated_duration_seconds: float
    queue_position: int
