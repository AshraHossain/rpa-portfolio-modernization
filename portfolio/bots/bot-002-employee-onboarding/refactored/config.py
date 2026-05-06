"""BOT-002 configuration — all values from environment variables."""
import datetime
from pydantic import Field
from pydantic_settings import BaseSettings


class Bot002Config(BaseSettings):
    database_url: str = Field(...)
    redis_url: str = Field(default="redis://redis:6379")
    log_level: str = Field(default="INFO")
    metrics_port: int = Field(default=8002)

    hr_base_url: str = Field(...)
    hr_token_url: str = Field(...)
    hr_client_id: str = Field(...)
    hr_client_secret: str = Field(...)

    itsm_base_url: str = Field(...)
    itsm_api_key: str = Field(...)

    facilities_base_url: str = Field(...)
    facilities_token_url: str = Field(...)
    facilities_client_id: str = Field(...)
    facilities_client_secret: str = Field(...)

    class Config:
        env_file = ".env"
