"""Tests for configuration module."""

import os
from unittest.mock import patch

import pytest
from pydantic import ValidationError

from mcp_server.config import Settings


class TestSettings:
    """Tests for Settings class."""

    def test_default_settings(self, monkeypatch):
        """Test default settings values (isolate from .env / env overrides)."""
        defaults = {
            "KANOPARTY_API_BASE_URL": "https://www.kanoparty.gr/api/v1/mobile",
            "KANOPARTY_ENVIRONMENT": "development",
        }
        for key, value in defaults.items():
            monkeypatch.setenv(key, value)
        settings = Settings()

        assert settings.api_base_url == "https://www.kanoparty.gr/api/v1/mobile"
        assert settings.api_timeout == 30
        assert settings.api_max_retries == 3
        assert settings.api_retry_delay == 1.0
        assert settings.server_name == "KanoParty MCP Server"
        assert settings.server_version == "1.0.0"
        assert settings.log_level == "INFO"
        assert settings.environment == "development"
        assert settings.cache_profile_ttl == 300
        assert settings.cache_venue_ttl == 600
        assert settings.cache_max_size == 1000
        assert settings.max_concurrent_requests == 10
        assert settings.response_max_items == 50
        assert settings.response_max_chars == 5000
        assert settings.health_check_enabled is True
        # jwt_secret_key defaults to None, but may be empty string from env
        assert settings.jwt_secret_key is None or settings.jwt_secret_key == ""

    def test_api_url_property(self, monkeypatch):
        """Test api_url property strips trailing slashes."""
        monkeypatch.setenv("KANOPARTY_API_BASE_URL", "https://www.kanoparty.gr/api/v1/mobile")
        settings = Settings()
        assert settings.api_url == "https://www.kanoparty.gr/api/v1/mobile"

        # Test with trailing slash
        settings = Settings(api_base_url="https://example.com/api/")
        assert settings.api_url == "https://example.com/api"

    def test_api_url_property_no_trailing_slash(self):
        """Test api_url property works with no trailing slash."""
        settings = Settings(api_base_url="https://example.com/api")
        assert settings.api_url == "https://example.com/api"

    @patch.dict(os.environ, {"KANOPARTY_API_BASE_URL": "https://custom.api.com/v1"})
    def test_env_var_override_api_base_url(self):
        """Test environment variable overrides api_base_url."""
        settings = Settings()
        assert settings.api_base_url == "https://custom.api.com/v1"

    @patch.dict(os.environ, {"KANOPARTY_API_TIMEOUT": "60"})
    def test_env_var_override_api_timeout(self):
        """Test environment variable overrides api_timeout."""
        settings = Settings()
        assert settings.api_timeout == 60

    @patch.dict(os.environ, {"KANOPARTY_SERVER_NAME": "Custom MCP Server"})
    def test_env_var_override_server_name(self):
        """Test environment variable overrides server_name."""
        settings = Settings()
        assert settings.server_name == "Custom MCP Server"

    @patch.dict(os.environ, {"KANOPARTY_SERVER_VERSION": "2.0.0"})
    def test_env_var_override_server_version(self):
        """Test environment variable overrides server_version."""
        settings = Settings()
        assert settings.server_version == "2.0.0"

    @patch.dict(os.environ, {"KANOPARTY_LOG_LEVEL": "DEBUG"})
    def test_env_var_override_log_level(self):
        """Test environment variable overrides log_level."""
        settings = Settings()
        assert settings.log_level == "DEBUG"

    @patch.dict(os.environ, {"KANOPARTY_JWT_SECRET_KEY": "my-secret-key"})
    def test_env_var_override_jwt_secret_key(self):
        """Test environment variable overrides jwt_secret_key."""
        settings = Settings()
        assert settings.jwt_secret_key == "my-secret-key"

    @patch.dict(
        os.environ,
        {
            "KANOPARTY_API_BASE_URL": "https://custom.api.com",
            "KANOPARTY_API_TIMEOUT": "45",
            "KANOPARTY_LOG_LEVEL": "WARNING",
        },
    )
    def test_multiple_env_var_overrides(self):
        """Test multiple environment variable overrides."""
        settings = Settings()
        assert settings.api_base_url == "https://custom.api.com"
        assert settings.api_timeout == 45
        assert settings.log_level == "WARNING"

    def test_case_insensitive_env_vars(self):
        """Test that environment variables are case insensitive."""
        with patch.dict(os.environ, {"kanoparty_log_level": "DEBUG"}):
            settings = Settings()
            assert settings.log_level == "DEBUG"

    def test_extra_env_vars_ignored(self):
        """Test that extra environment variables are ignored."""
        with patch.dict(os.environ, {"KANOPARTY_UNKNOWN_SETTING": "value"}):
            # Should not raise an error
            settings = Settings()
            assert settings.server_name == "KanoParty MCP Server"

    def test_direct_initialization(self):
        """Test direct initialization with kwargs."""
        settings = Settings(
            api_base_url="https://test.api.com",
            api_timeout=15,
            server_name="Test Server",
            server_version="2.0.0",
            log_level="ERROR",
            jwt_secret_key="test-secret",
            environment="production",
        )

        assert settings.api_base_url == "https://test.api.com"
        assert settings.api_timeout == 15
        assert settings.server_name == "Test Server"
        assert settings.server_version == "2.0.0"
        assert settings.log_level == "ERROR"
        assert settings.jwt_secret_key == "test-secret"
        assert settings.environment == "production"

    def test_is_production_property(self):
        """Test is_production property."""
        settings = Settings(environment="production")
        assert settings.is_production is True
        assert settings.is_development is False

        settings = Settings(environment="development")
        assert settings.is_production is False
        assert settings.is_development is True

    def test_debug_enabled_property(self):
        """Test debug_enabled property."""
        settings = Settings(log_level="DEBUG")
        assert settings.debug_enabled is True

        settings = Settings(log_level="INFO")
        assert settings.debug_enabled is False

    def test_log_level_uppercase_validator(self):
        """Test log level is automatically uppercased."""
        settings = Settings(log_level="debug")
        assert settings.log_level == "DEBUG"

    @patch.dict(os.environ, {"KANOPARTY_ENVIRONMENT": "staging"})
    def test_env_var_override_environment(self):
        """Test environment variable overrides environment."""
        settings = Settings()
        assert settings.environment == "staging"

    @patch.dict(os.environ, {"KANOPARTY_CACHE_PROFILE_TTL": "600"})
    def test_env_var_override_cache_ttl(self):
        """Test environment variable overrides cache TTL."""
        settings = Settings()
        assert settings.cache_profile_ttl == 600


class TestGlobalSettings:
    """Tests for global settings instance."""

    def test_global_settings_exists(self):
        """Test that global settings instance exists."""
        from mcp_server.config import settings

        assert settings is not None
        assert isinstance(settings, Settings)

    def test_global_settings_has_defaults(self):
        """Test that global settings has default values."""
        from mcp_server.config import settings

        # These may be overridden by environment, but should be valid types
        assert isinstance(settings.api_base_url, str)
        assert isinstance(settings.api_timeout, int)
        assert isinstance(settings.server_name, str)
        assert isinstance(settings.server_version, str)
        assert isinstance(settings.log_level, str)


class TestTransportSettings:
    """Tests for the transport settings."""

    def test_stdio_is_the_default_transport(self, monkeypatch):
        """Without configuration the server runs over stdio, not as a hosted service."""
        monkeypatch.delenv("KANOPARTY_TRANSPORT", raising=False)
        settings = Settings(_env_file=None)

        assert settings.transport == "stdio"
        assert settings.is_hosted is False

    def test_http_transport_means_hosted(self, monkeypatch):
        """KANOPARTY_TRANSPORT=http switches the server to hosted mode."""
        monkeypatch.setenv("KANOPARTY_TRANSPORT", "http")
        settings = Settings(_env_file=None)

        assert settings.transport == "http"
        assert settings.is_hosted is True

    def test_http_listener_defaults(self, monkeypatch):
        """The hosted listener binds all interfaces on port 8080 at /mcp."""
        for name in ("KANOPARTY_HTTP_HOST", "KANOPARTY_HTTP_PORT", "KANOPARTY_HTTP_PATH"):
            monkeypatch.delenv(name, raising=False)
        settings = Settings(_env_file=None)

        assert settings.http_host == "0.0.0.0"
        assert settings.http_port == 8080
        assert settings.http_path == "/mcp"

    def test_unknown_transport_is_rejected(self, monkeypatch):
        """A typo in the transport name stops the server at startup."""
        monkeypatch.setenv("KANOPARTY_TRANSPORT", "htpp")

        with pytest.raises(ValidationError):
            Settings(_env_file=None)


class TestDefaultAPIHost:
    """The default Mobile API URL must be one the API answers on."""

    def test_default_api_url_uses_the_www_host(self, monkeypatch):
        """kanoparty.gr redirects to www.kanoparty.gr, and the client follows no redirects."""
        monkeypatch.delenv("KANOPARTY_API_BASE_URL", raising=False)
        settings = Settings(_env_file=None)

        assert settings.api_base_url == "https://www.kanoparty.gr/api/v1/mobile"
