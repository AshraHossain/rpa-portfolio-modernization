"""Shared configuration base — loaded from environment variables at startup."""
from pydantic_settings import BaseSettings
from pydantic import Field


class BaseConfig(BaseSettings):
    """Common config fields shared by all bots."""
    database_url: str = Field(..., description="PostgreSQL DSN (asyncpg)")
    redis_url: str = Field(default="redis://redis:6379")
    log_level: str = Field(default="INFO")
    metrics_port: int = Field(default=8000)

    class Config:
        env_file = ".env"
        extra = "ignore"
