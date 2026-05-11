from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ESTIMATOR_", env_file=".env")

    host: str = "127.0.0.1"
    port: int = 8300
    reload: bool = False
    default_task_estimate_seconds: float = Field(default=1.0, gt=0)
    history_size: int = Field(default=1000, ge=1)
    k_neighbors: int = Field(default=5, ge=1)
    polynomial_degree: int = Field(default=2, ge=1, le=4)


settings = Settings()
