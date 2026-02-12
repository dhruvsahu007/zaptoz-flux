"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # AWS
    aws_region: str = "us-east-1"
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    
    # Bedrock
    bedrock_model_id: str = "anthropic.claude-3-sonnet-20240229-v1:0"
    bedrock_enabled: bool = True
    
    # App
    app_name: str = "Enterprise Brain - AI Control Tower"
    debug: bool = False
    cors_origins: str = "http://localhost:3000,http://localhost:3001"
    
    # WebSocket
    ws_heartbeat_interval: int = 30

    model_config = {"env_file": "../.env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()
