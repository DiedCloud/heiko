from typing import Any

from pydantic import BaseModel, Field


class EchoRequest(BaseModel):
    message: str | None = None
    data: dict[str, Any] = Field(default_factory=dict)


class SumRequest(BaseModel):
    values: list[float]


class SleepRequest(BaseModel):
    seconds: float = Field(ge=0)


class HashRequest(BaseModel):
    value: str
