from pydantic import AnyHttpUrl, Field, TypeAdapter
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="WORKER_", env_file=".env")

    host: str = "127.0.0.1"
    port: int = 8100
    reload: bool = False

    worker_id: str = "worker-1"
    public_url: AnyHttpUrl | None = None
    balancer_url: AnyHttpUrl = TypeAdapter(AnyHttpUrl).validate_python("http://127.0.0.1:8000")
    weight: int = Field(default=1, ge=1)
    cost_rate: float = Field(default=1.0, gt=0)

    auto_register: bool = True
    auto_poll: bool = True
    next_task_wait_timeout_seconds: float = Field(default=30.0, gt=0)
    request_timeout_seconds: float = Field(default=35.0, gt=0)
    max_sleep_seconds: float = Field(default=5.0, gt=0)


settings = Settings()
