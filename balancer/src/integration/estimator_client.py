import httpx
from pydantic import AnyHttpUrl, BaseModel

from src.domain.estimator import DurationEstimator


class PredictRequest(BaseModel):
    worker_vectors: dict[str, dict[str, float]]
    default_seconds: float


class PredictResponse(BaseModel):
    predictions: dict[str, float]


class ObserveRequest(BaseModel):
    vector: dict[str, float]
    actual_duration_seconds: float


class HttpDurationEstimator(DurationEstimator):
    def __init__(self, base_url: AnyHttpUrl, timeout_seconds: float) -> None:
        self.base_url = str(base_url).rstrip("/")
        self._client = httpx.Client(timeout=timeout_seconds)

    def predict_for_workers(
        self,
        worker_vectors: dict[str, dict[str, float]],
        default_seconds: float,
    ) -> dict[str, float]:
        response = self._client.post(
            f"{self.base_url}/predict",
            json=PredictRequest(
                worker_vectors=worker_vectors,
                default_seconds=default_seconds,
            ).model_dump(mode="json"),
        )
        response.raise_for_status()
        return PredictResponse.model_validate(response.json()).predictions

    def observe(self, vector: dict[str, float], actual_seconds: float) -> None:
        response = self._client.post(
            f"{self.base_url}/observe",
            json=ObserveRequest(
                vector=vector,
                actual_duration_seconds=actual_seconds,
            ).model_dump(mode="json"),
        )
        response.raise_for_status()

    def close(self) -> None:
        self._client.close()
