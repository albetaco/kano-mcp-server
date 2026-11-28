"""Configuration management for MCP server."""

from typing import Literal, Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with production-ready configuration."""

    model_config = SettingsConfigDict(
        env_prefix="KANOPARTY_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Environment
    environment: Literal["development", "staging", "production"] = Field(
        default="development",
        description="Deployment environment",
    )

    # Transport
    transport: Literal["stdio", "http"] = Field(
        default="stdio",
        description="'stdio' for a local client, 'http' for a hosted service",
    )
    http_host: str = Field(
        default="0.0.0.0",
        description="Address the hosted service binds to",
    )
    http_port: int = Field(
        default=8080,
        ge=1,
        le=65535,
        description="Port the hosted service listens on",
    )
    http_path: str = Field(
        default="/mcp",
        description="Path of the MCP endpoint on the hosted service",
    )

    # OAuth sign-in (hosted mode only). All three are needed together.
    public_url: Optional[str] = Field(
        default=None,
        description="Public base URL of the hosted server, e.g. https://mcp.kanoparty.gr",
    )
    oauth_issuer: Optional[str] = Field(
        default=None,
        description="Issuer URL of the OAuth authorization server. Set it to offer OAuth sign-in",
    )
    exchange_token: Optional[str] = Field(
        default=None,
        description="This server's own service token for the token exchange. A secret",
    )

    # API Configuration
    api_base_url: str = Field(
        default="https://www.kanoparty.gr/api/v1/mobile",
        description="Base URL for KanoParty Mobile API",
    )
    api_timeout: int = Field(
        default=30,
        ge=1,
        le=300,
        description="API request timeout in seconds",
    )
    api_max_retries: int = Field(
        default=3,
        ge=0,
        le=10,
        description="Maximum number of API retry attempts",
    )
    api_retry_delay: float = Field(
        default=1.0,
        ge=0.1,
        le=60.0,
        description="Initial delay between retries in seconds (exponential backoff)",
    )

    # Server Configuration
    server_name: str = Field(
        default="KanoParty MCP Server",
        description="MCP server name",
    )
    server_version: str = Field(
        default="1.0.0",
        description="MCP server version",
    )

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        description="Logging level",
    )
    log_format: Literal["default", "json"] = Field(
        default="default",
        description="Log format: 'default' (human-readable) or 'json' (one JSON object per line)",
    )

    # JWT Configuration
    jwt_secret_key: Optional[str] = Field(
        default=None,
        description="JWT secret key for token validation (optional)",
    )
    access_token: Optional[str] = Field(
        default=None,
        description="JWT access token for API auth (from .env or KANOPARTY_ACCESS_TOKEN)",
    )

    # Cache Configuration
    cache_profile_ttl: int = Field(
        default=300,
        ge=0,
        le=3600,
        description="Profile cache TTL in seconds (0 to disable)",
    )
    cache_venue_ttl: int = Field(
        default=600,
        ge=0,
        le=3600,
        description="Venue cache TTL in seconds (0 to disable)",
    )
    cache_max_size: int = Field(
        default=1000,
        ge=100,
        le=10000,
        description="Maximum cache entries",
    )

    # Performance
    max_concurrent_requests: int = Field(
        default=10,
        ge=1,
        le=100,
        description="Maximum concurrent API requests",
    )
    response_max_items: int = Field(
        default=50,
        ge=10,
        le=500,
        description="Maximum items in list responses",
    )
    response_max_chars: int = Field(
        default=5000,
        ge=1000,
        le=50000,
        description="Maximum characters in text responses",
    )

    # Health Check
    health_check_enabled: bool = Field(
        default=True,
        description="Enable health check endpoint",
    )

    # OpenTelemetry (optional)
    otel_enabled: bool = Field(
        default=False,
        description="Enable OpenTelemetry tracing and metrics",
    )
    otel_exporter_otlp_endpoint: Optional[str] = Field(
        default=None,
        description="OTLP exporter endpoint (e.g. http://localhost:4318). If unset, OTel is no-op.",
    )
    otel_service_name: str = Field(
        default="kanoparty-mcp-server",
        description="Service name for OpenTelemetry resource",
    )

    @field_validator("log_level", mode="before")
    @classmethod
    def uppercase_log_level(cls, v: str) -> str:
        """Ensure log level is uppercase."""
        return v.upper() if isinstance(v, str) else v

    @property
    def api_url(self) -> str:
        """Get full API base URL."""
        return self.api_base_url.rstrip("/")

    @property
    def resource_url(self) -> Optional[str]:
        """The URL of the MCP endpoint, which OAuth tokens for this server are bound to."""
        if not self.public_url:
            return None
        return f"{self.public_url.rstrip('/')}{self.http_path}"

    @property
    def is_hosted(self) -> bool:
        """Check if the server runs as a hosted service shared by many callers."""
        return self.transport == "http"

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment == "development"

    @property
    def debug_enabled(self) -> bool:
        """Check if debug mode is enabled."""
        return self.log_level == "DEBUG"


# Global settings instance
settings = Settings()
