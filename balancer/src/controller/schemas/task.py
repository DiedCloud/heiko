from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from src.domain.model.task import TaskStatus


class TaskCreate(BaseModel):
    id: UUID = Field(default_factory=uuid4, description="Client-side or generated task id.")
    payload: dict[str, Any] = Field(default_factory=dict, description="Opaque payload for worker.")
    features: dict[str, float] = Field(
        default_factory=dict,
        description="Numeric task features for future estimator input.",
    )
    estimated_duration_seconds: float | None = Field(
        default=None,
        gt=0,
        description="Optional duration estimate. If omitted, default estimator value is used.",
    )


class TaskRead(BaseModel):
    id: UUID = Field(description="Task id.")
    payload: dict[str, Any] = Field(description="Payload assigned to worker.")
    features: dict[str, float] = Field(description="Numeric features attached to task.")
    status: TaskStatus = Field(description="Current task lifecycle status.")
    selected_worker_id: str = Field(description="Worker selected by balancing algorithm.")
    estimated_duration_seconds: float = Field(description="Duration estimate used for scheduling.")
    actual_duration_seconds: float | None = Field(default=None, description="Observed execution time.")
    success: bool | None = Field(default=None, description="Whether worker reported success.")
    error: str | None = Field(default=None, description="Worker error text, if any.")


class TaskAccepted(BaseModel):
    task_id: UUID = Field(description="Accepted task id.")
    worker_id: str = Field(description="Worker queue selected for the task.")
    status: TaskStatus = Field(description="Initial task status.")
    estimated_duration_seconds: float = Field(description="Duration estimate used for scheduling.")
    queue_position: int = Field(description="Position in selected worker queue after acceptance.")


class QueuedTask(BaseModel):
    task_id: UUID = Field(description="Task id to execute.")
    worker_id: str = Field(description="Worker that owns this task.")
    payload: dict[str, Any] = Field(description="Payload for worker execution.")
    features: dict[str, float] = Field(description="Numeric task features.")
    estimated_duration_seconds: float = Field(description="Duration estimate used for scheduling.")


class TaskCompletion(BaseModel):
    actual_duration_seconds: float = Field(gt=0, description="Measured task execution duration.")
    success: bool = Field(default=True, description="Whether task execution succeeded.")
    error: str | None = Field(default=None, description="Execution error text if task failed.")
