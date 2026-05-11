from datetime import UTC, datetime

from pydantic import BaseModel, Field


class WorkerRuntimeStats(BaseModel):
    worker_id: str
    processed_tasks: int = 0
    failed_tasks: int = 0
    last_task_id: str | None = None
    last_error: str | None = None
    started_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    registered: bool = False
    polling: bool = False
