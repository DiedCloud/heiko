from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class QueuedTaskDto(BaseModel):
    task_id: UUID = Field(description="Task id assigned by the balancer.")
    worker_id: str = Field(description="Worker id expected to execute this task.")
    payload: dict[str, Any] = Field(description="Operation payload created by application request.")
    features: dict[str, float] = Field(description="Numeric features forwarded for diagnostics.")
    estimated_duration_seconds: float = Field(description="Balancer duration estimate for this task.")


class TaskResultDto(BaseModel):
    output: dict[str, Any] = Field(description="Operation-specific result payload.")
    duration_seconds: float = Field(description="Measured local execution duration.")
    success: bool = Field(description="Whether execution succeeded.")
    error: str | None = Field(default=None, description="Error text if execution failed.")


class ExecuteTaskRequest(BaseModel):
    task: QueuedTaskDto = Field(description="Task to execute locally without balancer polling.")
