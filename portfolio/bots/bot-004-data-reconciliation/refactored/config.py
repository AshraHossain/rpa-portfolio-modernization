"""BOT-004 configuration."""
from pydantic import Field
from pydantic_settings import BaseSettings


class Bot004Config(BaseSettings):
    database_url: str = Field(...)
    redis_url: str = Field(default="redis://redis:6379")
    log_level: str = Field(default="INFO")
    metrics_port: int = Field(default=8004)

    erp_base_url: str = Field(...)
    erp_token_url: str = Field(...)
    erp_client_id: str = Field(...)
    erp_client_secret: str = Field(...)

    bank_sftp_host: str = Field(...)
    bank_sftp_user: str = Field(...)
    bank_sftp_key_path: str = Field(...)
    bank_sftp_remote_path: str = Field(default="/outbound/statements")

    recon_match_tolerance: float = Field(default=0.05)
    recon_require_reference: bool = Field(default=True)

    class Config:
        env_file = ".env"
