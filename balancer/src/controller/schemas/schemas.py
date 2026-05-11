from src.controller.schemas.config import AlgorithmConfig
from src.controller.schemas.stats import BalancerStats
from src.controller.schemas.task import (
    QueuedTask,
    TaskAccepted,
    TaskCompletion,
    TaskCreate,
    TaskRead,
)
from src.controller.schemas.worker import WorkerCreate, WorkerPatch, WorkerRead
from src.domain.model.task import TaskStatus


TaskState = TaskRead
WorkerState = WorkerRead

__all__ = [
    "AlgorithmConfig",
    "BalancerStats",
    "QueuedTask",
    "TaskAccepted",
    "TaskCompletion",
    "TaskCreate",
    "TaskRead",
    "TaskState",
    "TaskStatus",
    "WorkerCreate",
    "WorkerPatch",
    "WorkerRead",
    "WorkerState",
]
