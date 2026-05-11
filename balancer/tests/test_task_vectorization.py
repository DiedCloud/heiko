from uuid import uuid4

from src.domain.model.task import TaskInput
from src.domain.task_vectorization import build_task_features


def test_payload_value_features_walk_nested_lists_and_dicts() -> None:
    features = build_task_features(
        TaskInput(
            id=uuid4(),
            payload={
                "operation": "nested",
                "items": [1, {"count": 2, "label": "abc"}, [True, 4.5]],
                "meta": {"enabled": False, "name": "xy"},
            },
        )
    )

    assert features["task::numeric_count"] == 5.0
    assert features["task::numeric_sum"] == 8.5
    assert features["task::numeric_mean"] == 1.7
    assert features["task::string_total_length"] == 11.0
    assert features["task::list_total_length"] == 9.0
    assert features["task::max_list_length"] == 3.0


def test_task_features_add_dynamic_operation_and_endpoint_features() -> None:
    features = build_task_features(
        TaskInput(
            id=uuid4(),
            payload={"operation": "image-resize"},
            route_path="/api/images/resize",
            route_method="post",
        )
    )

    assert features["task::operation::image-resize"] == 1.0
    assert features["task::route_path::api_images_resize"] == 1.0
    assert features["task::route_method::POST"] == 1.0
    assert features["task::endpoint::POST_api_images_resize"] == 1.0
