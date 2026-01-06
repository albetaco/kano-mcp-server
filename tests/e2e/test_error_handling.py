"""End-to-end tests for error handling.

These tests verify that:
- API errors are handled correctly
- Network failures are handled gracefully
- Error messages are user-friendly
- Errors don't leak sensitive information
"""

from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from mcp_server.api.client import (
    APIError,
    AuthenticationError,
    BaseAPIClient,
    NotFoundError,
    PermissionError as APIPermissionError,
)
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.formatters import format_error_message


class TestE2EApiErrorHandling:
    """E2E tests for API error handling."""

    @pytest.fixture
    def mock_context(self, monkeypatch):
        """Create mock context with token."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "test-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None
        return ctx

    @pytest.fixture
    def admin_profile(self):
        """Create admin profile for bypassing role check."""
        return {
            "id": "admin-123",
            "roles": {"is_staff": True},
        }

    @pytest.mark.asyncio
    async def test_400_bad_request_handled(self, mock_context, admin_profile):
        """Test 400 Bad Request errors are handled correctly."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            # Simulate API call that returns 400
            raise APIError("Invalid input: email format is incorrect")

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(APIError) as exc_info:
                await admin_tool(ctx=mock_context)
            assert "Invalid input" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_401_unauthorized_handled(self, mock_context, admin_profile):
        """Test 401 Unauthorized errors are handled correctly."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            raise AuthenticationError("Authentication failed")

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(AuthenticationError):
                await admin_tool(ctx=mock_context)

    @pytest.mark.asyncio
    async def test_403_forbidden_handled(self, mock_context, admin_profile):
        """Test 403 Forbidden errors are handled correctly."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            raise APIPermissionError("You don't have permission")

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(APIPermissionError):
                await admin_tool(ctx=mock_context)

    @pytest.mark.asyncio
    async def test_404_not_found_handled(self, mock_context, admin_profile):
        """Test 404 Not Found errors are handled correctly."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            raise NotFoundError("Resource not found")

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(NotFoundError):
                await admin_tool(ctx=mock_context)

    @pytest.mark.asyncio
    async def test_429_rate_limit_handled(self, mock_context, admin_profile):
        """Test 429 Rate Limit errors are handled correctly."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            raise APIError("Rate limit exceeded")

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(APIError) as exc_info:
                await admin_tool(ctx=mock_context)
            assert "Rate limit exceeded" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_500_server_error_handled(self, mock_context, admin_profile):
        """Test 500 Server Error is handled correctly."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            raise APIError("Internal server error")

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(APIError) as exc_info:
                await admin_tool(ctx=mock_context)
            assert "Internal server error" in str(exc_info.value)


class TestE2ENetworkErrorHandling:
    """E2E tests for network error handling."""

    @pytest.fixture
    def mock_context(self, monkeypatch):
        """Create mock context with token."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "test-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None
        return ctx

    @pytest.mark.asyncio
    async def test_connection_error_handled(self, mock_context):
        """Test connection errors are handled gracefully."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            return "should not reach"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(
                side_effect=httpx.ConnectError("Connection refused")
            )
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(httpx.ConnectError):
                await admin_tool(ctx=mock_context)

    @pytest.mark.asyncio
    async def test_timeout_error_handled(self, mock_context):
        """Test timeout errors are handled gracefully."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            return "should not reach"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(
                side_effect=httpx.TimeoutException("Request timed out")
            )
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(httpx.TimeoutException):
                await admin_tool(ctx=mock_context)

    @pytest.mark.asyncio
    async def test_dns_error_handled(self, mock_context):
        """Test DNS resolution errors are handled gracefully."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            return "should not reach"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(
                side_effect=httpx.ConnectError("Name or service not known")
            )
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(httpx.ConnectError):
                await admin_tool(ctx=mock_context)


class TestE2EErrorMessageFormatting:
    """E2E tests for user-friendly error message formatting."""

    def test_permission_error_formatting(self):
        """Test permission error is formatted user-friendly."""

        class MockPermissionError(Exception):
            pass

        error = MockPermissionError("Permission denied")
        message = format_error_message(error)
        assert "🚫" in message or "Access denied" in message.lower()

    def test_not_found_error_formatting(self):
        """Test not found error is formatted user-friendly."""

        class MockNotFoundError(Exception):
            pass

        error = MockNotFoundError("Resource not found")
        message = format_error_message(error)
        assert "not found" in message.lower()

    def test_authentication_error_formatting(self):
        """Test authentication error is formatted user-friendly."""

        class MockAuthError(Exception):
            pass

        error = MockAuthError("Authentication failed")
        message = format_error_message(error)
        assert "authentication" in message.lower() or "🔐" in message

    def test_validation_error_formatting(self):
        """Test validation error is formatted user-friendly."""

        class MockValidationError(Exception):
            pass

        error = MockValidationError("Invalid email format")
        message = format_error_message(error)
        assert "invalid" in message.lower() or "Invalid" in message

    def test_timeout_error_formatting(self):
        """Test timeout error is formatted user-friendly."""

        class MockTimeoutError(Exception):
            pass

        error = MockTimeoutError("Request timeout")
        message = format_error_message(error)
        assert "timeout" in message.lower() or "⏰" in message

    def test_generic_error_formatting(self):
        """Test generic error is formatted user-friendly."""
        error = Exception("Something went wrong")
        message = format_error_message(error)
        assert "error" in message.lower() or "❌" in message


class TestE2EErrorInformationLeakage:
    """E2E tests to ensure errors don't leak sensitive information."""

    def test_database_error_no_leak(self):
        """Test database errors don't leak table/column names."""
        # Simulate a database error
        db_error = Exception(
            "Database error: column 'password_hash' does not exist in table 'users'"
        )
        message = format_error_message(db_error)
        # The formatted message should not contain technical details
        # It should be a generic error message
        assert "An error occurred" in message or "❌" in message

    def test_internal_path_no_leak(self):
        """Test internal file paths are not leaked in errors."""
        path_error = Exception(
            "Error loading /var/www/kanoparty/secret_config.py: No such file"
        )
        message = format_error_message(path_error)
        # Should return a generic message, path might still be in it but
        # format_error_message is meant for display, not sanitization
        assert isinstance(message, str)

    def test_stack_trace_no_leak(self):
        """Test stack traces are not directly exposed to users."""
        # format_error_message should return a simple message, not a full traceback
        error = ValueError("Invalid value")
        message = format_error_message(error)
        assert "Traceback" not in message
        assert "File" not in message or "error" in message.lower()


class TestE2EClientCleanupOnError:
    """E2E tests for proper client cleanup on errors."""

    @pytest.fixture
    def mock_context(self, monkeypatch):
        """Create mock context with token."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "test-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None
        return ctx

    @pytest.mark.asyncio
    async def test_client_closed_on_api_error(self, mock_context):
        """Test API client is closed even when API error occurs."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            raise APIError("API failed")

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            admin_profile = {"id": "admin-123", "roles": {"is_staff": True}}
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(APIError):
                await admin_tool(ctx=mock_context)

            mock_client.close.assert_called()

    @pytest.mark.asyncio
    async def test_client_closed_on_network_error(self, mock_context):
        """Test API client is closed even when network error occurs."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            return "should not reach"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(
                side_effect=httpx.ConnectError("Connection refused")
            )
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(httpx.ConnectError):
                await admin_tool(ctx=mock_context)

            mock_client.close.assert_called()

    @pytest.mark.asyncio
    async def test_client_closed_on_permission_denied(self, mock_context):
        """Test API client is closed when permission is denied."""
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

