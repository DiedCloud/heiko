import heapq
from collections import deque
from dataclasses import dataclass
from math import sqrt

@dataclass(slots=True)
class Observation:
    vector: dict[str, float]
    actual_duration_seconds: float


class KNearestTaskEstimator:
    def __init__(
        self,
        default_task_estimate_seconds: float,
        history_size: int,
        k_neighbors: int,
        polynomial_degree: int,
    ) -> None:
        self.default_task_estimate_seconds = default_task_estimate_seconds
        self.history_size = history_size
        self.k_neighbors = k_neighbors
        self.polynomial_degree = polynomial_degree
        self._observations: deque[Observation] = deque(maxlen=history_size)

    def predict_for_workers(
        self,
        worker_vectors: dict[str, dict[str, float]],
        default_seconds: float,
    ) -> dict[str, float]:
        if not worker_vectors:
            return {}
        return {
            worker_id: self._predict(vector, default_seconds)
            for worker_id, vector in worker_vectors.items()
        }

    def observe(self, vector: dict[str, float], actual_duration_seconds: float) -> None:
        self._observations.append(
            Observation(vector=vector, actual_duration_seconds=actual_duration_seconds)
        )

    def _predict(self, vector: dict[str, float], default_seconds: float) -> float:
        if not self._observations:
            return self._fallback_estimate(default_seconds)

        neighbors = heapq.nsmallest(
            min(self.k_neighbors, len(self._observations)),
            (
                (
                    self._distance(vector, observation.vector),
                    observation.actual_duration_seconds,
                )
                for observation in self._observations
            ),
            key=lambda item: item[0],
        )

        if not neighbors:
            return self._fallback_estimate(default_seconds)
        if neighbors[0][0] == 0:
            return max(neighbors[0][1], 0.000001)

        estimate = self._polynomial_estimate(neighbors)
        if estimate is None:
            estimate = self._weighted_average(neighbors)
        return max(estimate, 0.000001)

    def _fallback_estimate(self, default_seconds: float) -> float:
        return max(default_seconds or self.default_task_estimate_seconds, 0.000001)

    @staticmethod
    def _distance(left: dict[str, float], right: dict[str, float]) -> float:
        keys = set(left) | set(right)
        return sqrt(sum((left.get(key, 0.0) - right.get(key, 0.0)) ** 2 for key in keys))

    @staticmethod
    def _weighted_average(neighbors: list[tuple[float, float]]) -> float:
        weighted_sum = 0.0
        total_weight = 0.0
        for distance, duration in neighbors:
            weight = 1.0 / max(distance, 1e-9)
            weighted_sum += weight * duration
            total_weight += weight
        if total_weight == 0:
            return sum(duration for _, duration in neighbors) / len(neighbors)
        return weighted_sum / total_weight

    def _polynomial_estimate(self, neighbors: list[tuple[float, float]]) -> float | None:
        degree = min(self.polynomial_degree, len(neighbors) - 1)
        if degree < 1:
            return None

        xs = [distance for distance, _ in neighbors]
        ys = [duration for _, duration in neighbors]
        weights = [1.0 / max(distance, 1e-6) for distance in xs]
        coefficients = self._solve_weighted_least_squares(xs, ys, weights, degree)
        if coefficients is None:
            return None
        return coefficients[0] # или сумма (coefficient * (0.0 ** i))

    def _solve_weighted_least_squares(
        self,
        xs: list[float],
        ys: list[float],
        weights: list[float],
        degree: int,
    ) -> list[float] | None:
        size = degree + 1
        matrix = [[0.0 for _ in range(size)] for _ in range(size)]
        rhs = [0.0 for _ in range(size)]

        for row in range(size):
            for col in range(size):
                matrix[row][col] = sum(
                    weight * (x ** (row + col))
                    for x, weight in zip(xs, weights, strict=True)
                )
            rhs[row] = sum(
                weight * y * (x ** row)
                for x, y, weight in zip(xs, ys, weights, strict=True)
            )

        return self._gaussian_elimination(matrix, rhs)

    @staticmethod
    def _gaussian_elimination(
        matrix: list[list[float]],
        rhs: list[float],
    ) -> list[float] | None:
        size = len(rhs)
        for pivot in range(size):
            # строка с максимальным элементом среди [pivot:] столбцов
            pivot_row = max(range(pivot, size), key=lambda row: abs(matrix[row][pivot]))
            if abs(matrix[pivot_row][pivot]) < 1e-9:
                return None
            # меняем эти строки местами, теперь максимальный элемент на главной диагонали
            if pivot_row != pivot:
                matrix[pivot], matrix[pivot_row] = matrix[pivot_row], matrix[pivot]
                rhs[pivot], rhs[pivot_row] = rhs[pivot_row], rhs[pivot]

            pivot_value = matrix[pivot][pivot]
            for col in range(pivot, size):
                matrix[pivot][col] /= pivot_value
            rhs[pivot] /= pivot_value

            for row in range(size):
                if row == pivot:
                    continue
                factor = matrix[row][pivot]
                if factor == 0:
                    continue
                for col in range(pivot, size):
                    matrix[row][col] -= factor * matrix[pivot][col]
                rhs[row] -= factor * rhs[pivot]
        return rhs
