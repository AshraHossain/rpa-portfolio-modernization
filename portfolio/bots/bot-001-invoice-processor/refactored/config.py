"""BOT-001 configuration — all values from environment variables."""
from pydantic import Field
from pydantic_settings import BaseSettings


class Bot001Config(BaseSettings):
    database_url: str = Field(..., description="PostgreSQL DSN")
    redis_url: str = Field(default="redis://redis:6379")
    log_level: str = Field(default="INFO")
    metrics_port: int = Field(default=8001)

    supplier_portal_base_url: str = Field(..., description="Supplier portal base URL")
    supplier_portal_token_url: str = Field(..., description="OAuth2 token endpoint")
    supplier_portal_client_id: str = Field(...)
    supplier_portal_client_secret: str = Field(...)

    erp_base_url: str = Field(..., description="ERP system base URL")
    erp_token_url: str = Field(...)
    erp_client_id: str = Field(...)
    erp_client_secret: str = Field(...)

    invoice_batch_size: int = Field(default=100)
    enable_ui_fallback: bool = Field(default=False, description="Playwright fallback if API unavailable")

    class Config:
        env_file = ".env"
