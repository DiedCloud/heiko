from pydantic import AnyHttpUrl, Field, TypeAdapter
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GENERATOR_", env_file=".env")

    host: str = "127.0.0.1"
    port: int = 8200
    reload: bool = False

    balancer_url: AnyHttpUrl = TypeAdapter(AnyHttpUrl).validate_python("http://127.0.0.1:8000")
    request_timeout_seconds: float = Field(default=5.0, gt=0)
    dry_run: bool = False

    default_rate_per_second: float = Field(default=1.0, gt=0)
    default_burst_size: int = Field(default=10, ge=1)
    max_rate_per_second: float = Field(default=100.0, gt=0)


settings = Settings()
