from fastapi import APIRouter

from src.common.di_container import di
from src.domain.model import ObserveRequest, PredictRequest, PredictResponse


router = APIRouter()


@router.get("/healthcheck")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/predict", response_model=PredictResponse)
def predict(payload: PredictRequest) -> PredictResponse:
    predictions = di.get_estimator().predict_for_workers(
        payload.worker_vectors,
        payload.default_seconds,
    )
    return PredictResponse(predictions=predictions)


@router.post("/observe", status_code=202)
def observe(payload: ObserveRequest) -> dict[str, str]:
    di.get_estimator().observe(payload.vector, payload.actual_duration_seconds)
    return {"status": "accepted"}
