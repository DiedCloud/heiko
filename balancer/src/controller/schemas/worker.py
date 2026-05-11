from pydantic import AnyHttpUrl, BaseModel, Field


class WorkerRouteCreate(BaseModel):
    public_path: str = Field(description="Public API path that balancer should expose.")
    methods: list[str] = Field(
        default_factory=lambda: ["POST"],
        description="HTTP methods accepted by this public path.",
    )
    operation: str = Field(description="Worker operation name placed into queued task payload.")
    estimated_duration_seconds: float | None = Field(
        default=None,
        gt=0,
        description="Optional default duration estimate for tasks created from this route.",
    )
    description: str | None = Field(default=None, description="Route description for OpenAPI docs.")


class WorkerRouteRead(BaseModel):
    public_path: str = Field(description="Public API path exposed by the balancer.")
    methods: list[str] = Field(description="HTTP methods accepted by this route.")
    operation: str = Field(description="Worker operation assigned to requests on this route.")
    estimated_duration_seconds: float | None = Field(
        default=None,
        description="Default duration estimate for tasks created from this route.",
    )
    description: str | None = Field(default=None, description="Route description for OpenAPI docs.")


class WorkerCreate(BaseModel):
    id: str = Field(min_length=1, description="Stable worker identifier.")
    endpoint_url: AnyHttpUrl | None = Field(
        default=None,
        description="Optional direct worker URL. Current pull-worker mode does not require it.",
    )
    weight: int = Field(default=1, ge=1, description="Relative capacity for weighted algorithms.")
    cost_rate: float = Field(
        default=1.0,
        gt=0,
        description="External resource cost per unit of estimated execution time.",
    )
    routes: list[WorkerRouteCreate] = Field(
        default_factory=list,
        description="Application endpoints supported by this worker.",
    )


class WorkerPatch(BaseModel):
    endpoint_url: AnyHttpUrl | None = Field(default=None, description="Updated direct worker URL.")
    weight: int | None = Field(default=None, ge=1, description="Updated relative capacity.")
    cost_rate: float | None = Field(default=None, gt=0, description="Updated worker cost rate.")
    active: bool | None = Field(default=None, description="Whether this worker can receive new tasks.")


class WorkerRead(BaseModel):
    id: str = Field(description="Stable worker identifier.")
    endpoint_url: AnyHttpUrl | None = Field(default=None, description="Optional direct worker URL.")
    weight: int = Field(description="Relative capacity for weighted algorithms.")
    cost_rate: float = Field(description="External resource cost per estimated second.")
    routes: list[WorkerRouteRead] = Field(description="Application endpoints supported by worker.")
    active: bool = Field(description="Whether worker is eligible for new tasks.")
    queued_tasks: int = Field(description="Number of tasks currently queued for this worker.")
    queued_estimated_seconds: float = Field(description="Sum of estimated durations in worker queue.")
    dispatched_tasks: int = Field(description="Number of tasks pulled by this worker.")
    completed_tasks: int = Field(description="Number of successfully completed tasks.")
    failed_tasks: int = Field(description="Number of failed tasks.")
    total_actual_duration_seconds: float = Field(
        description="Total observed execution time for this worker.",
    )
    total_actual_cost: float = Field(
        description="Total actual external cost for this worker.",
    )
    avg_response_time_seconds: float | None = Field(
        default=None,
        description="Arithmetic mean observed response time.",
    )
