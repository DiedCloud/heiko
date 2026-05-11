from pytest import approx

from src.domain.estimator import KNearestTaskEstimator


def test_polynomial_estimate_returns_intercept_at_zero_distance() -> None:
    estimator = KNearestTaskEstimator(
        default_task_estimate_seconds=1.0,
        history_size=10,
        k_neighbors=3,
        polynomial_degree=2,
    )

    estimate = estimator._polynomial_estimate([(1.0, 3.0), (2.0, 5.0), (3.0, 7.0)])

    assert estimate == approx(1.0)
