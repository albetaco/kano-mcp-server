"""Tests for permissions module."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mcp_server.api.client import APIError
from mcp_server.auth.permissions import (
    UserRoles,
    _extract_token_from_context,
    extract_user_roles,
    get_user_profile,
    require_role,
    require_venue_access,
)


class TestUserRoles:
    """Tests for UserRoles constants."""

    def test_role_constants(self):
        """Test role constant values."""
        assert UserRoles.ADMIN == "admin"
        assert UserRoles.MANAGER == "manager"
        assert UserRoles.PARTNER == "partner"
        assert UserRoles.CUSTOMER == "customer"


class TestExtractUserRoles:
    """Tests for extract_user_roles function."""

    def test_admin_role_from_is_staff(self):
        """Test admin role extraction from is_staff."""
        profile = {"roles": {"is_staff": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.ADMIN in roles

    def test_admin_role_from_is_superuser(self):
        """Test admin role extraction from is_superuser."""
        profile = {"roles": {"is_superuser": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.ADMIN in roles

    def test_admin_role_from_is_admin(self):
        """Test admin role extraction from is_admin."""
        profile = {"roles": {"is_admin": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.ADMIN in roles

    def test_manager_role(self):
        """Test manager role extraction."""
        profile = {"roles": {"is_manager": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.MANAGER in roles

    def test_partner_role(self):
        """Test partner role extraction."""
        profile = {"roles": {"is_partner": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.PARTNER in roles

    def test_multiple_roles(self):
        """Test multiple roles extraction."""
        profile = {"roles": {"is_staff": True, "is_manager": True, "is_partner": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.ADMIN in roles
        assert UserRoles.MANAGER in roles
        assert UserRoles.PARTNER in roles

    def test_default_customer_role(self):
        """Test default customer role when no specific roles."""
        profile = {"roles": {}}
        roles = extract_user_roles(profile)
        assert roles == [UserRoles.CUSTOMER]

    def test_empty_profile(self):
        """Test customer role for empty profile."""
        profile = {}
        roles = extract_user_roles(profile)
        assert roles == [UserRoles.CUSTOMER]

    def test_service_token_without_scopes_has_no_role(self):
        """A service token is a program, not a customer, whatever its scopes."""
        profile = {
            "user": {"id": "service-token:1"},
            "roles": {"is_admin": False, "is_manager": False, "is_partner": False},
            "auth": {"kind": "service_token", "scopes": []},
        }

        assert extract_user_roles(profile) == []

    def test_service_token_with_admin_read_is_admin_only(self):
        """A service token gets the admin role from its scope and nothing else."""
        profile = {
            "user": {"id": "service-token:1"},
            "roles": {"is_admin": True, "is_manager": False, "is_partner": False},
            "auth": {"kind": "service_token", "scopes": ["admin:read"]},
        }

        assert extract_user_roles(profile) == [UserRoles.ADMIN]

    def test_user_without_special_roles_is_a_customer(self):
        """A person who is neither admin, manager nor partner is a customer."""
        profile = {
            "user": {"id": "user-1"},
            "roles": {"is_admin": False, "is_manager": False, "is_partner": False},
            "auth": {"kind": "user", "scopes": []},
        }

        assert extract_user_roles(profile) == [UserRoles.CUSTOMER]


class TestExtractTokenFromContext:
    """Tests for _extract_token_from_context function."""

    def test_token_from_context_state_access_token(self):
        """Test token extraction from context state with 'access_token' key."""
        ctx = MagicMock()
        ctx.get_state.side_effect = lambda key: "test_token_123" if key == "access_token" else None

        token = _extract_token_from_context(ctx)
        assert token == "test_token_123"

    def test_token_from_context_state_token(self):
        """Test token extraction from context state with 'token' key."""
        ctx = MagicMock()

        def get_state_mock(key):
            if key == "token":
                return "token_456"
            return None

        ctx.get_state.side_effect = get_state_mock

        token = _extract_token_from_context(ctx)
        assert token == "token_456"

    def test_token_from_context_state_auth_token(self):
        """Test token extraction from context state with 'auth_token' key."""
        ctx = MagicMock()

        def get_state_mock(key):
            if key == "auth_token":
                return "auth_token_789"
            return None

        ctx.get_state.side_effect = get_state_mock

        token = _extract_token_from_context(ctx)
        assert token == "auth_token_789"

    def test_token_from_request_headers(self):
        """Test token extraction from request headers in context."""
        ctx = MagicMock()

        def get_state_mock(key):
            if key == "request":
                return {"headers": {"authorization": "Bearer header_token_xyz"}}
            return None

        ctx.get_state.side_effect = get_state_mock

        token = _extract_token_from_context(ctx)
        assert token == "header_token_xyz"

    def test_token_from_environment(self, monkeypatch):
        """Test token extraction from environment variable."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "env_token_abc")
        ctx = MagicMock()
        ctx.get_state.return_value = None

        token = _extract_token_from_context(ctx)
        assert token == "env_token_abc"

    def test_no_context_uses_environment(self, monkeypatch):
        """Test token extraction with no context falls back to environment."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "fallback_token")

        token = _extract_token_from_context(None)
        assert token == "fallback_token"

    def test_no_token_available(self, monkeypatch):
        """Test None returned when no token available."""
        monkeypatch.delenv("KANOPARTY_ACCESS_TOKEN", raising=False)
        ctx = MagicMock()
        ctx.get_state.return_value = None

        with patch("mcp_server.auth.permissions.settings") as mock_settings:
            mock_settings.access_token = None
            token = _extract_token_from_context(ctx)
            assert token is None

    def test_bearer_prefix_case_insensitive(self):
        """Test Bearer prefix is handled case-insensitively."""
        ctx = MagicMock()

        def get_state_mock(key):
            if key == "request":
                return {"headers": {"authorization": "BEARER uppercase_token"}}
            return None

        ctx.get_state.side_effect = get_state_mock

        token = _extract_token_from_context(ctx)
        assert token == "uppercase_token"

    def test_priority_context_state_over_environment(self, monkeypatch):
        """Test context state takes priority over environment variable."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "env_token")
        ctx = MagicMock()
        ctx.get_state.side_effect = lambda key: "context_token" if key == "access_token" else None

        token = _extract_token_from_context(ctx)
        assert token == "context_token"


class TestGetUserProfile:
    """Tests for get_user_profile function."""

    @pytest.mark.asyncio
    async def test_get_user_profile_success(self):
        """Test successful profile retrieval."""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.data = {
            "id": "user-123",
            "email": "test@example.com",
            "roles": {"is_manager": True},
        }
        mock_client.get = AsyncMock(return_value=mock_response)

        result = await get_user_profile(mock_client)

        assert result["id"] == "user-123"
        assert result["email"] == "test@example.com"
        mock_client.get.assert_called_once_with("/auth/user-profile/")

    @pytest.mark.asyncio
    async def test_get_user_profile_api_error(self):
        """Test profile retrieval handles API error."""
        mock_client = MagicMock()
        mock_client.get = AsyncMock(side_effect=APIError("Network error", 500))

        with pytest.raises(APIError):
            await get_user_profile(mock_client)

    @pytest.mark.asyncio
    async def test_get_user_profile_not_authenticated(self):
        """Test profile retrieval handles 401 error."""
        mock_client = MagicMock()
        mock_client.get = AsyncMock(side_effect=APIError("Not authenticated"))

        with pytest.raises(APIError) as exc_info:
            await get_user_profile(mock_client)
        assert "Not authenticated" in str(exc_info.value)


class TestRequireRoleDecorator:
    """Tests for require_role decorator."""

    @pytest.fixture
    def mock_context(self, monkeypatch):
        """Create mock context with token."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "test-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None  # Force env fallback
        return ctx

    @pytest.mark.asyncio
    async def test_require_role_admin_allowed(self, mock_context):
        """Test admin role is allowed when required."""
        admin_profile = {
            "id": "admin-123",
            "roles": {"is_staff": True},
        }

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            return f"Admin: {user_profile['id']}"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await admin_tool(ctx=mock_context)
            assert "admin-123" in result

    @pytest.mark.asyncio
    async def test_require_role_denied(self, mock_context):
        """Test access denied when user lacks required role."""
        customer_profile = {
            "id": "customer-123",
            "roles": {},  # No special roles = customer
        }

        @require_role([UserRoles.ADMIN])
        async def admin_only_tool(ctx=None, user_profile=None, api_client=None):
            return "Should not reach here"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=customer_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError) as exc_info:
                await admin_only_tool(ctx=mock_context)
            assert "Access denied" in str(exc_info.value)
            assert "admin" in str(exc_info.value).lower()

    @pytest.mark.asyncio
    async def test_require_role_multiple_allowed(self, mock_context):
        """Test multiple roles can be allowed."""
        manager_profile = {
            "id": "manager-123",
            "roles": {"is_manager": True},
        }

        @require_role([UserRoles.ADMIN, UserRoles.MANAGER])
        async def admin_or_manager_tool(ctx=None, user_profile=None, api_client=None):
            return f"Manager: {user_profile['id']}"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await admin_or_manager_tool(ctx=mock_context)
            assert "manager-123" in result

    @pytest.mark.asyncio
    async def test_require_role_no_token(self, monkeypatch):
        """Test error when no token provided."""
        monkeypatch.delenv("KANOPARTY_ACCESS_TOKEN", raising=False)
        ctx = MagicMock()
        ctx.get_state.return_value = None

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            return "Should not reach here"

        with patch("mcp_server.auth.permissions.settings") as mock_settings:
            mock_settings.access_token = None
            with pytest.raises(PermissionError) as exc_info:
                await admin_tool(ctx=ctx)
            assert "No authentication token" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_require_role_injects_profile_and_client(self, mock_context):
        """Test that decorator injects user_profile and api_client."""
        admin_profile = {
            "id": "admin-123",
            "roles": {"is_staff": True},
        }
        injected_profile = None
        injected_client = None

        @require_role([UserRoles.ADMIN])
        async def capture_injected(ctx=None, user_profile=None, api_client=None):
            nonlocal injected_profile, injected_client
            injected_profile = user_profile
            injected_client = api_client
            return "ok"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            await capture_injected(ctx=mock_context)
            assert injected_profile == admin_profile
            assert injected_client is not None

    @pytest.mark.asyncio
    async def test_require_role_closes_client_on_success(self, mock_context):
        """Test that API client is closed after successful execution."""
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
    async def test_require_role_closes_client_on_error(self, mock_context):
        """Test that API client is closed even when permission is denied."""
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
    async def test_require_role_context_from_args(self, monkeypatch):
        """Test decorator extracts context from args if not in kwargs."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "test-token")
        ctx = MagicMock()
        # Make context return None to force env fallback
        ctx.get_state.return_value = None

        admin_profile = {"id": "admin-123", "roles": {"is_staff": True}}

        @require_role([UserRoles.ADMIN])
        async def tool_with_ctx_arg(ctx, user_profile=None, api_client=None):
            return "ok"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            # Pass context as positional arg
            result = await tool_with_ctx_arg(ctx)
            assert result == "ok"

    @pytest.mark.asyncio
    async def test_require_role_partner_allowed(self, mock_context):
        """Test partner role is allowed when required."""
        partner_profile = {
            "id": "partner-123",
            "roles": {"is_partner": True},
        }

        @require_role([UserRoles.PARTNER])
        async def partner_tool(ctx=None, user_profile=None, api_client=None):
            return f"Partner: {user_profile['id']}"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=partner_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await partner_tool(ctx=mock_context)
            assert "partner-123" in result

    @pytest.mark.asyncio
    async def test_require_role_customer_allowed(self, mock_context):
        """Test customer role is allowed when required."""
        customer_profile = {
            "id": "customer-123",
            "roles": {},  # No specific roles = customer
        }

        @require_role([UserRoles.CUSTOMER])
        async def customer_tool(ctx=None, user_profile=None, api_client=None):
            return f"Customer: {user_profile['id']}"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=customer_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await customer_tool(ctx=mock_context)
            assert "customer-123" in result


class TestRequireVenueAccessDecorator:
    """Tests for require_venue_access decorator."""

    @pytest.fixture
    def mock_context(self, monkeypatch):
        """Create mock context with token."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "test-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None
        return ctx

    @pytest.mark.asyncio
    async def test_venue_access_allowed(self, mock_context):
        """Test access allowed when manager has venue access."""
        manager_profile = {
            "id": "manager-123",
            "roles": {
                "is_manager": True,
                "manager_venues": ["venue-1", "venue-2"],
            },
        }

        @require_venue_access("venue_slug")
        async def venue_tool(venue_slug, ctx=None, user_profile=None, api_client=None):
            return f"Access to {venue_slug}"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await venue_tool(venue_slug="venue-1", ctx=mock_context)
            assert "venue-1" in result

    @pytest.mark.asyncio
    async def test_venue_access_denied_no_permission(self, mock_context):
        """Test access denied when manager doesn't have venue access."""
        manager_profile = {
            "id": "manager-123",
            "roles": {
                "is_manager": True,
                "manager_venues": ["venue-1"],  # Only has access to venue-1
            },
        }

        @require_venue_access("venue_slug")
        async def venue_tool(venue_slug, ctx=None, user_profile=None, api_client=None):
            return "Should not reach"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError) as exc_info:
                await venue_tool(venue_slug="venue-3", ctx=mock_context)
            assert "venue-3" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_venue_access_denied_not_manager(self, mock_context):
        """Test access denied when user is not a manager."""
        customer_profile = {
            "id": "customer-123",
            "roles": {},  # Not a manager
        }

        @require_venue_access("venue_slug")
        async def venue_tool(venue_slug, ctx=None, user_profile=None, api_client=None):
            return "Should not reach"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=customer_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError) as exc_info:
                await venue_tool(venue_slug="venue-1", ctx=mock_context)
            assert "Manager role required" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_venue_access_no_token(self, monkeypatch):
        """Test error when no token provided."""
        monkeypatch.delenv("KANOPARTY_ACCESS_TOKEN", raising=False)
        ctx = MagicMock()
        ctx.get_state.return_value = None

        @require_venue_access("venue_slug")
        async def venue_tool(venue_slug, ctx=None, user_profile=None, api_client=None):
            return "Should not reach"

        with patch("mcp_server.auth.permissions.settings") as mock_settings:
            mock_settings.access_token = None
            with pytest.raises(PermissionError) as exc_info:
                await venue_tool(venue_slug="venue-1", ctx=ctx)
            assert "No authentication token" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_venue_access_missing_venue_slug(self, mock_context):
        """Test error when venue_slug parameter is missing."""
        manager_profile = {
            "id": "manager-123",
            "roles": {
                "is_manager": True,
                "manager_venues": ["venue-1"],
            },
        }

        @require_venue_access("venue_slug")
        async def venue_tool(ctx=None, user_profile=None, api_client=None):
            return "Should not reach"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(ValueError) as exc_info:
                await venue_tool(ctx=mock_context)
            assert "venue_slug" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_venue_access_custom_param_name(self, mock_context):
        """Test venue access with custom parameter name."""
        manager_profile = {
            "id": "manager-123",
            "roles": {
                "is_manager": True,
                "manager_venues": ["my-venue"],
            },
        }

        @require_venue_access("custom_venue")
        async def venue_tool(custom_venue, ctx=None, user_profile=None, api_client=None):
            return f"Access to {custom_venue}"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await venue_tool(custom_venue="my-venue", ctx=mock_context)
            assert "my-venue" in result

    @pytest.mark.asyncio
    async def test_venue_access_injects_profile_and_client(self, mock_context):
        """Test that decorator injects user_profile and api_client."""
        manager_profile = {
            "id": "manager-123",
            "roles": {
                "is_manager": True,
                "manager_venues": ["venue-1"],
            },
        }
        injected_profile = None
        injected_client = None

        @require_venue_access("venue_slug")
        async def capture_injected(venue_slug, ctx=None, user_profile=None, api_client=None):
            nonlocal injected_profile, injected_client
            injected_profile = user_profile
            injected_client = api_client
            return "ok"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            await capture_injected(venue_slug="venue-1", ctx=mock_context)
            assert injected_profile == manager_profile
            assert injected_client is not None

    @pytest.mark.asyncio
    async def test_venue_access_closes_client_on_success(self, mock_context):
        """Test that API client is closed after successful execution."""
        manager_profile = {
            "id": "manager-123",
            "roles": {
                "is_manager": True,
                "manager_venues": ["venue-1"],
            },
        }

        @require_venue_access("venue_slug")
        async def venue_tool(venue_slug, ctx=None, user_profile=None, api_client=None):
            return "success"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            await venue_tool(venue_slug="venue-1", ctx=mock_context)
            mock_client.close.assert_called_once()

    @pytest.mark.asyncio
    async def test_venue_access_closes_client_on_error(self, mock_context):
        """Test that API client is closed even when permission is denied."""
        manager_profile = {
            "id": "manager-123",
            "roles": {
                "is_manager": True,
                "manager_venues": ["venue-1"],
            },
        }

        @require_venue_access("venue_slug")
        async def venue_tool(venue_slug, ctx=None, user_profile=None, api_client=None):
            return "should not reach"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError):
                await venue_tool(venue_slug="venue-3", ctx=mock_context)
            mock_client.close.assert_called_once()

    @pytest.mark.asyncio
    async def test_venue_access_empty_venues_list(self, mock_context):
        """Test access denied when manager has empty venues list."""
        manager_profile = {
            "id": "manager-123",
            "roles": {
                "is_manager": True,
                "manager_venues": [],  # Empty list
            },
        }

        @require_venue_access("venue_slug")
        async def venue_tool(venue_slug, ctx=None, user_profile=None, api_client=None):
            return "Should not reach"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError) as exc_info:
                await venue_tool(venue_slug="any-venue", ctx=mock_context)
            assert "don't have permission" in str(exc_info.value)


class TestProfileCacheIsolation:
    """Each token must get its own cached profile."""

    @pytest.mark.asyncio
    async def test_profiles_are_cached_per_token(self):
        """Tokens that share their first 16 characters do not share a profile.

        Every HS256 JWT starts with the same encoded header, so a cache key
        built from the token prefix is the same for all users.
        """
        from mcp_server.utils.cache import get_profile_cache

        await get_profile_cache().clear()
        shared_prefix = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9."
        manager_profile = {"user": {"id": "manager-1"}, "roles": {"is_manager": True}}
        customer_profile = {"user": {"id": "customer-1"}, "roles": {}}

        def client_for(token, profile):
            client = MagicMock()
            client.access_token = token
            client.get = AsyncMock(return_value=MagicMock(data=profile))
            return client

        manager = client_for(shared_prefix + "manager-payload.sig", manager_profile)
        customer = client_for(shared_prefix + "customer-payload.sig", customer_profile)

        assert await get_user_profile(manager) == manager_profile
        assert await get_user_profile(customer) == customer_profile
        # Second round is served from the cache and must stay separate.
        assert await get_user_profile(manager) == manager_profile
        assert await get_user_profile(customer) == customer_profile
        await get_profile_cache().clear()


class TestTokenLookupByTransport:
    """Where the caller's token comes from in each transport."""

    @staticmethod
    def _settings(hosted):
        settings = MagicMock()
        settings.is_hosted = hosted
        settings.access_token = "settings-token"
        return settings

    def test_hosted_mode_ignores_environment_token(self, monkeypatch):
        """A hosted server never acts with a token from its own environment."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "env-token")
        ctx = MagicMock()
        ctx.get_state.return_value = "state-token"

        with (
            patch("mcp_server.auth.permissions.settings", self._settings(hosted=True)),
            patch("mcp_server.auth.permissions.get_access_token", return_value=None),
        ):
            assert _extract_token_from_context(ctx) is None

    def test_hosted_mode_uses_the_request_token(self, monkeypatch):
        """A hosted server acts with the token that came with the request."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "env-token")
        verified = MagicMock(token="request-token")

        with (
            patch("mcp_server.auth.permissions.settings", self._settings(hosted=True)),
            patch("mcp_server.auth.permissions.get_access_token", return_value=verified),
        ):
            assert _extract_token_from_context(MagicMock()) == "request-token"

    def test_stdio_mode_keeps_the_environment_fallback(self, monkeypatch):
        """A local stdio server still reads its one token from the environment."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "env-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None

        with (
            patch("mcp_server.auth.permissions.settings", self._settings(hosted=False)),
            patch("mcp_server.auth.permissions.get_access_token", return_value=None),
        ):
            assert _extract_token_from_context(ctx) == "env-token"
