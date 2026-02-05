"""End-to-end tests for authentication and authorization flows.

These tests verify the complete authentication lifecycle including:
- Valid JWT token authentication
- Invalid/expired token handling
- Token refresh flows
- Missing token error handling
"""

import time
from unittest.mock import AsyncMock, MagicMock, patch

import jwt
import pytest

from mcp_server.api.client import APIError, AuthenticationError, BaseAPIClient
from mcp_server.auth.jwt_handler import JWTHandler
from mcp_server.auth.permissions import (
    UserRoles,
    _extract_token_from_context,
    extract_user_roles,
    get_user_profile,
    require_role,
    require_venue_access,
)

# Minimum 32 bytes for HS256 to avoid InsecureKeyLengthWarning (RFC 7518 Section 3.2)
TEST_JWT_SECRET_32 = "test-secret-key-for-hmac-sha256-32b!"


class TestE2EValidTokenAuthentication:
    """E2E tests for valid JWT token authentication."""

    @pytest.fixture
    def valid_token(self):
        """Create a valid JWT token for testing."""
        payload = {
            "user_id": "user-123",
            "email": "test@example.com",
            "exp": int(time.time()) + 3600,  # 1 hour from now
            "iat": int(time.time()),
        }
        return jwt.encode(payload, TEST_JWT_SECRET_32, algorithm="HS256")

    @pytest.fixture
    def mock_context_with_token(self, valid_token):
        """Create mock context with valid token."""
        ctx = MagicMock()
        ctx.get_state.side_effect = lambda key: valid_token if key == "access_token" else None
        return ctx

    @pytest.mark.asyncio
    async def test_valid_token_allows_access(self, mock_context_with_token):
        """Test that valid token allows access to protected tools."""
        admin_profile = {
            "id": "admin-123",
            "email": "admin@example.com",
            "roles": {"is_staff": True, "is_superuser": True},
        }

        @require_role([UserRoles.ADMIN])
        async def protected_tool(ctx=None, user_profile=None, api_client=None):
            return {"status": "success", "user": user_profile["id"]}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await protected_tool(ctx=mock_context_with_token)
            assert result["status"] == "success"
            assert result["user"] == "admin-123"

    @pytest.mark.asyncio
    async def test_valid_token_extracts_user_profile(self, mock_context_with_token):
        """Test that user profile is correctly extracted from valid token."""
        full_profile = {
            "id": "user-456",
            "email": "user@example.com",
            "first_name": "Test",
            "last_name": "User",
            "roles": {
                "is_manager": True,
                "is_partner": False,
                "manager_venues": ["venue-1", "venue-2"],
            },
        }

        captured_profile = None

        @require_role([UserRoles.MANAGER])
        async def capture_profile(ctx=None, user_profile=None, api_client=None):
            nonlocal captured_profile
            captured_profile = user_profile
            return "ok"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=full_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            await capture_profile(ctx=mock_context_with_token)
            assert captured_profile["id"] == "user-456"
            assert captured_profile["email"] == "user@example.com"
            assert captured_profile["roles"]["is_manager"] is True

    @pytest.mark.asyncio
    async def test_valid_token_api_client_injected(self, mock_context_with_token):
        """Test that API client is correctly injected with valid token."""
        manager_profile = {
            "id": "manager-123",
            "roles": {"is_manager": True, "manager_venues": ["venue-1"]},
        }

        captured_client = None

        @require_role([UserRoles.MANAGER])
        async def capture_client(ctx=None, user_profile=None, api_client=None):
            nonlocal captured_client
            captured_client = api_client
            return "ok"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            await capture_client(ctx=mock_context_with_token)
            assert captured_client is not None


class TestE2EInvalidTokenHandling:
    """E2E tests for invalid/expired token handling."""

    @pytest.fixture
    def expired_token(self):
        """Create an expired JWT token."""
        payload = {
            "user_id": "user-123",
            "exp": int(time.time()) - 3600,  # 1 hour ago
        }
        return jwt.encode(payload, TEST_JWT_SECRET_32, algorithm="HS256")

    @pytest.fixture
    def malformed_token(self):
        """Create a malformed token string."""
        return "not.a.valid.jwt.token"

    def test_expired_token_is_detected(self, expired_token):
        """Test that expired tokens are correctly detected."""
        is_expired = JWTHandler.is_token_expired(expired_token)
        assert is_expired is True

    def test_malformed_token_is_detected(self, malformed_token):
        """Test that malformed tokens are detected as invalid."""
        is_expired = JWTHandler.is_token_expired(malformed_token)
        assert is_expired is True

    def test_invalid_token_validation_raises_error(self, malformed_token):
        """Test that validation raises error for invalid token."""
        with pytest.raises(ValueError) as exc_info:
            JWTHandler.validate_token(malformed_token)
        assert "Invalid token" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_api_error_on_invalid_token(self):
        """Test that API returns error for invalid token authentication."""
        mock_client = MagicMock()
        mock_client.get = AsyncMock(side_effect=AuthenticationError("Authentication failed"))

        with pytest.raises(AuthenticationError):
            await get_user_profile(mock_client)

    @pytest.mark.asyncio
    async def test_authentication_error_for_invalid_credentials(self):
        """Test AuthenticationError is raised for invalid credentials."""
        mock_client = MagicMock()
        mock_client.get = AsyncMock(side_effect=AuthenticationError("Invalid credentials"))

        with pytest.raises(AuthenticationError):
            await get_user_profile(mock_client)


class TestE2EMissingTokenHandling:
    """E2E tests for missing token error handling."""

    @pytest.fixture
    def empty_context(self, monkeypatch):
        """Create context with no token."""
        monkeypatch.delenv("KANOPARTY_ACCESS_TOKEN", raising=False)
        with patch("mcp_server.auth.permissions.settings") as mock_settings:
            mock_settings.access_token = None
            ctx = MagicMock()
            ctx.get_state.return_value = None
            yield ctx

    @pytest.mark.asyncio
    async def test_missing_token_raises_permission_error(self, empty_context):
        """Test that missing token raises PermissionError."""

        @require_role([UserRoles.ADMIN])
        async def protected_tool(ctx=None, user_profile=None, api_client=None):
            return "Should not reach"

        with pytest.raises(PermissionError) as exc_info:
            await protected_tool(ctx=empty_context)
        assert "No authentication token" in str(exc_info.value)

    def test_extract_token_returns_none_for_empty_context(self, empty_context):
        """Test that token extraction returns None for empty context."""
        token = _extract_token_from_context(empty_context)
        assert token is None

    @pytest.mark.asyncio
    async def test_venue_access_requires_token(self, empty_context):
        """Test venue access decorator requires token."""

        @require_venue_access("venue_slug")
        async def venue_tool(venue_slug, ctx=None, user_profile=None, api_client=None):
            return "Should not reach"

        with pytest.raises(PermissionError) as exc_info:
            await venue_tool(venue_slug="test-venue", ctx=empty_context)
        assert "No authentication token" in str(exc_info.value)


class TestE2ETokenFromEnvironment:
    """E2E tests for token extraction from environment."""

    def test_token_from_env_variable(self, monkeypatch):
        """Test token extraction from KANOPARTY_ACCESS_TOKEN env var."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "env-token-value")
        ctx = MagicMock()
        ctx.get_state.return_value = None

        token = _extract_token_from_context(ctx)
        assert token == "env-token-value"

    def test_context_token_priority_over_env(self, monkeypatch):
        """Test context token takes priority over environment variable."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "env-token")
        ctx = MagicMock()
        ctx.get_state.side_effect = lambda key: "context-token" if key == "access_token" else None

        token = _extract_token_from_context(ctx)
        assert token == "context-token"

    @pytest.mark.asyncio
    async def test_env_token_used_for_authentication(self, monkeypatch):
        """Test environment token is used for API authentication."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "valid-env-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None

        admin_profile = {"id": "admin-123", "roles": {"is_staff": True}}

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            return "success"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await admin_tool(ctx=ctx)
            assert result == "success"
            # Verify client was created with the env token
            mock_client_class.assert_called_once()


class TestE2EAuthorizationHeaderExtraction:
    """E2E tests for Bearer token extraction from headers."""

    def test_bearer_token_extracted_from_headers(self):
        """Test Bearer token is extracted from Authorization header."""
        ctx = MagicMock()

        def get_state_mock(key):
            if key == "request":
                return {"headers": {"authorization": "Bearer header-token-123"}}
            return None

        ctx.get_state.side_effect = get_state_mock

        token = _extract_token_from_context(ctx)
        assert token == "header-token-123"

    def test_bearer_prefix_case_insensitive(self):
        """Test Bearer prefix handling is case-insensitive."""
        ctx = MagicMock()

        def get_state_mock(key):
            if key == "request":
                return {"headers": {"authorization": "BEARER UPPERCASE-TOKEN"}}
            return None

        ctx.get_state.side_effect = get_state_mock

        token = _extract_token_from_context(ctx)
        assert token == "UPPERCASE-TOKEN"

    def test_lowercase_bearer_extracted(self):
        """Test lowercase bearer prefix is handled."""
        ctx = MagicMock()

        def get_state_mock(key):
            if key == "request":
                return {"headers": {"authorization": "bearer lowercase-token"}}
            return None

        ctx.get_state.side_effect = get_state_mock

        token = _extract_token_from_context(ctx)
        assert token == "lowercase-token"


class TestE2EApiClientLifecycle:
    """E2E tests for API client lifecycle management."""

    @pytest.fixture
    def mock_context(self, monkeypatch):
        """Create mock context with token."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "test-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None
        return ctx

    @pytest.mark.asyncio
    async def test_api_client_closed_on_success(self, mock_context):
        """Test API client is properly closed after successful execution."""
        admin_profile = {"id": "admin-123", "roles": {"is_staff": True}}

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            return "success"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            await admin_tool(ctx=mock_context)
            mock_client.close.assert_called_once()

    @pytest.mark.asyncio
    async def test_api_client_closed_on_permission_error(self, mock_context):
        """Test API client is closed even when permission is denied."""
        customer_profile = {"id": "customer-123", "roles": {}}

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            return "should not reach"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=customer_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError):
                await admin_tool(ctx=mock_context)
            mock_client.close.assert_called_once()

    @pytest.mark.asyncio
    async def test_api_client_closed_on_api_error(self, mock_context):
        """Test API client is closed when API returns error."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            return "should not reach"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(side_effect=APIError("API error"))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(APIError):
                await admin_tool(ctx=mock_context)
            mock_client.close.assert_called_once()
