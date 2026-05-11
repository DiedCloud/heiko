from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    worker_vectors: dict[str, dict[str, float]] = Field(default_factory=dict)
    default_seconds: float = Field(gt=0)


class PredictResponse(BaseModel):
    predictions: dict[str, float]


class ObserveRequest(BaseModel):
    vector: dict[str, float] = Field(default_factory=dict)
    actual_duration_seconds: float = Field(gt=0)
