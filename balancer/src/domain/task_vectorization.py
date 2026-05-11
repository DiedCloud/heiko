import re
from math import fsum
from typing import Any

from src.domain.model.task import TaskInput


def vectorize_task_for_workers(
    task: TaskInput,
    worker_ids: list[str],
) -> dict[str, dict[str, float]]:
    return {
        worker_id: {
            **build_task_features(task),
            **build_worker_features(worker_id),
        }
        for worker_id in worker_ids
    }


def build_task_features(task: TaskInput) -> dict[str, float]:
    payload = task.payload
    operation = str(payload.get("operation", "unknown"))
    features = {
        "task::payload_keys": float(len(payload)),
        "task::estimated_duration_seconds": float(task.estimated_duration_seconds or 0.0),
        f"task::operation::{_feature_token(operation)}": 1.0,
        "task::payload_total_size": float(_payload_total_size(payload)),
    }
    if task.route_path is not None:
        features[f"task::route_path::{_feature_token(task.route_path)}"] = 1.0
    if task.route_method is not None:
        route_method = task.route_method.upper()
        features[f"task::route_method::{_feature_token(route_method)}"] = 1.0
        if task.route_path is not None:
            endpoint = f"{route_method} {task.route_path}"
            features[f"task::endpoint::{_feature_token(endpoint)}"] = 1.0
    features.update(_payload_value_features(payload))
    for key, value in task.features.items():
        features[f"feature::{key}"] = float(value)
    return features


def build_worker_features(worker_id: str) -> dict[str, float]:
    return {f"worker::{worker_id}": 1.0}


def _payload_value_features(payload: dict[str, Any]) -> dict[str, float]:
    numeric_values: list[float] = []
    string_lengths: list[int] = []
    container_lengths: list[int] = []
    for value in payload.values():
        _collect_payload_value_features(
            value,
            numeric_values,
            string_lengths,
            container_lengths,
        )
    return {
        "task::numeric_count": float(len(numeric_values)),
        "task::numeric_sum": fsum(numeric_values) if numeric_values else 0.0,
        "task::numeric_mean": (fsum(numeric_values) / len(numeric_values)) if numeric_values else 0.0,
        "task::string_total_length": float(sum(string_lengths)),
        "task::list_total_length": float(sum(container_lengths)),
        "task::max_list_length": float(max(container_lengths, default=0)),
    }


def _collect_payload_value_features(
    value: Any,
    numeric_values: list[float],
    string_lengths: list[int],
    container_lengths: list[int],
) -> None:
    if isinstance(value, bool):
        numeric_values.append(float(value))
    elif isinstance(value, (int, float)):
        numeric_values.append(float(value))
    elif isinstance(value, str):
        string_lengths.append(len(value))
    elif isinstance(value, list):
        container_lengths.append(len(value))
        for item in value:
            _collect_payload_value_features(
                item,
                numeric_values,
                string_lengths,
                container_lengths,
            )
    elif isinstance(value, dict):
        container_lengths.append(len(value))
        for item in value.values():
            _collect_payload_value_features(
                item,
                numeric_values,
                string_lengths,
                container_lengths,
            )


def _payload_total_size(payload: dict[str, Any]) -> int:
    total = 0
    for key, value in payload.items():
        total += len(str(key))
        total += len(str(value))
    return total


def _feature_token(value: str) -> str:
    token = re.sub(r"[^a-zA-Z0-9_.-]+", "_", value.strip())
    return token.strip("_") or "unknown"
