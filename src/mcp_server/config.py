"""Configuration management for MCP server."""

import os
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(
        env_prefix="KANOPARTY_",
        case_sensitive=False,
        extra="ignore",
    )

    # API Configuration
    api_base_url: str = Field(
        default="https://kanoparty.gr/api/v1/mobile",
        description="Base URL for KanoParty Mobile API",
    )
    api_timeout: int = Field(
        default=30,
        description="API request timeout in seconds",
    )

    # Server Configuration
    server_name: str = Field(
        default="KanoParty MCP Server",
        description="MCP server name",
    )
    server_version: str = Field(
        default="0.1.0",
        description="MCP server version",
    )

    # Logging
    log_level: str = Field(
        default="INFO",
        description="Logging level",
    )

    # JWT Configuration (if needed for token validation)
    jwt_secret_key: Optional[str] = Field(
        default=None,
        description="JWT secret key for token validation (optional)",
    )

    @property
    def api_url(self) -> str:
        """Get full API base URL."""
        return self.api_base_url.rstrip("/")


# Global settings instance
settings = Settings()

