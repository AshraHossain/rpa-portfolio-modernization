"""BOT-005 configuration."""
from pydantic import Field
from pydantic_settings import BaseSettings


class Bot005Config(BaseSettings):
    database_url: str = Field(...)
    redis_url: str = Field(default="redis://redis:6379")
    log_level: str = Field(default="INFO")
    metrics_port: int = Field(default=8005)

    compliance_portal_base_url: str = Field(...)
    compliance_portal_api_key: str = Field(...)
    compliance_control_ids: str = Field(
        default="ACCESS_CTRL_001,ACCESS_CTRL_002,DATA_ENC_001,INCIDENT_001,PATCH_MGMT_001,VENDOR_001"
    )
    audit_output_dir: str = Field(default="/app/audit-output")

    class Config:
        env_file = ".env"
