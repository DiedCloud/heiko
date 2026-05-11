from datetime import datetime

from pydantic import BaseModel, Field


class WorkerStatsDto(BaseModel):
    worker_id: str = Field(description="Worker identifier used during balancer registration.")
    processed_tasks: int = Field(description="Number of successfully processed tasks.")
    failed_tasks: int = Field(description="Number of tasks that failed during local execution.")
    last_task_id: str | None = Field(default=None, description="Last task id seen by this worker.")
    last_error: str | None = Field(default=None, description="Last execution or polling error.")
    started_at: datetime = Field(description="Worker service startup timestamp.")
    registered: bool = Field(description="Whether worker successfully registered in balancer.")
    polling: bool = Field(description="Whether background long-poll loop is running.")


class OperationsDto(BaseModel):
    operations: list[str] = Field(description="Operation names this worker can execute.")


class PollOnceResultDto(BaseModel):
    task_id: str | None = Field(default=None, description="Executed task id, if a task was available.")
    executed: bool = Field(description="Whether one task was fetched and executed.")
