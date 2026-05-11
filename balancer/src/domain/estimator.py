class DurationEstimator:
    def predict_for_workers(
        self,
        worker_vectors: dict[str, dict[str, float]],
        default_seconds: float,
    ) -> dict[str, float]:
        raise NotImplementedError

    def observe(self, vector: dict[str, float], actual_seconds: float) -> None:
        raise NotImplementedError

    def close(self) -> None:
        return None


class ProvidedOrDefaultEstimator(DurationEstimator):
    def __init__(self, default_seconds: float) -> None:
        self._default_seconds = default_seconds
        self.observations: list[tuple[dict[str, float], str, float]] = []

    def predict_for_workers(
        self,
        worker_vectors: dict[str, dict[str, float]],
        default_seconds: float,
    ) -> dict[str, float]:
        estimate = max(default_seconds or self._default_seconds, 0.000001)
        return {worker_id: estimate for worker_id in worker_vectors}

    def observe(self, vector: dict[str, float], actual_seconds: float) -> None:
        self.observations.append((vector, "selected", actual_seconds))
