from datetime import UTC, datetime

from pydantic import BaseModel, Field


class GeneratorStats(BaseModel):
    generated_tasks: int = 0
    accepted_tasks: int = 0
    failed_requests: int = 0
    running: bool = False
    active_profile: str | None = None
    last_error: str | None = None
    started_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
