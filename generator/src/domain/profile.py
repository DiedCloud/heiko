from enum import StrEnum

from pydantic import BaseModel, Field

from src.domain.task import WorkerOperation


class TrafficProfileName(StrEnum):
    MIXED = "mixed"
    CPU_LIGHT = "cpu_light"
    IO_WAIT = "io_wait"
    ECHO = "echo"


class TrafficProfile(BaseModel):
    name: TrafficProfileName
    operations: list[WorkerOperation]
    estimated_duration_seconds: float = Field(gt=0)


PROFILES: dict[TrafficProfileName, TrafficProfile] = {
    TrafficProfileName.MIXED: TrafficProfile(
        name=TrafficProfileName.MIXED,
        operations=[
            WorkerOperation.ECHO,
            WorkerOperation.SUM,
            WorkerOperation.SLEEP,
            WorkerOperation.HASH,
        ],
        estimated_duration_seconds=0.5,
    ),
    TrafficProfileName.CPU_LIGHT: TrafficProfile(
        name=TrafficProfileName.CPU_LIGHT,
        operations=[WorkerOperation.SUM, WorkerOperation.HASH],
        estimated_duration_seconds=0.2,
    ),
    TrafficProfileName.IO_WAIT: TrafficProfile(
        name=TrafficProfileName.IO_WAIT,
        operations=[WorkerOperation.SLEEP],
        estimated_duration_seconds=1.0,
    ),
    TrafficProfileName.ECHO: TrafficProfile(
        name=TrafficProfileName.ECHO,
        operations=[WorkerOperation.ECHO],
        estimated_duration_seconds=0.1,
    ),
}
