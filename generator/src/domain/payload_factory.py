import random
from typing import Any

from src.domain.profile import PROFILES, TrafficProfileName
from src.domain.task import GeneratedTask, WorkerOperation


class PayloadFactory:
    def build_task(
        self,
        profile_name: TrafficProfileName,
        operation: WorkerOperation | None = None,
    ) -> GeneratedTask:
        profile = PROFILES[profile_name]
        selected_operation = operation or random.choice(profile.operations)
        payload = self._payload_for(selected_operation)
        return GeneratedTask(
            payload=payload,
            features=self._features_for(selected_operation, payload),
            estimated_duration_seconds=profile.estimated_duration_seconds,
        )

    def list_profiles(self) -> list[str]:
        return [profile.value for profile in TrafficProfileName]

    def list_operations(self) -> list[str]:
        return [operation.value for operation in WorkerOperation]

    def _payload_for(self, operation: WorkerOperation) -> dict[str, Any]:
        match operation:
            case WorkerOperation.ECHO:
                return {
                    "operation": operation.value,
                    "message": "generated request",
                    "sequence": random.randint(1, 1_000_000),
                }
            case WorkerOperation.SUM:
                values = [random.randint(1, 100) for _ in range(random.randint(2, 8))]
                return {"operation": operation.value, "values": values}
            case WorkerOperation.SLEEP:
                return {"operation": operation.value, "seconds": round(random.uniform(0.05, 1.0), 3)}
            case WorkerOperation.HASH:
                return {"operation": operation.value, "value": f"item-{random.randint(1, 1_000_000)}"}

    def _features_for(self, operation: WorkerOperation, payload: dict[str, Any]) -> dict[str, float]:
        match operation:
            case WorkerOperation.SUM:
                values = payload.get("values", [])
                return {"items": float(len(values)) if isinstance(values, list) else 0.0}
            case WorkerOperation.SLEEP:
                return {"sleep_seconds": float(payload.get("seconds", 0.0))}
            case WorkerOperation.HASH:
                return {"bytes": float(len(str(payload.get("value", ""))))}
            case WorkerOperation.ECHO:
                return {"payload_keys": float(len(payload))}
