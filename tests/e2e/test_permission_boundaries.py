"""End-to-end tests for permission boundaries.

These tests verify that:
- Admin can access admin tools
- Manager can only access their venues
- Partner can only access their quote requests
- Customer can only access their bookings
- Unauthorized access is blocked
- Permission boundaries between roles are enforced
"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mcp_server.auth.permissions import (
    UserRoles,
    extract_user_roles,
    require_role,
    require_venue_access,
)


class TestE2EAdminPermissions:
    """E2E tests for admin role permissions."""

    @pytest.fixture
    def admin_profile(self):
        """Create admin user profile."""
        return {
            "id": "admin-123",
            "email": "admin@example.com",
            "roles": {
                "is_staff": True,
                "is_superuser": True,
                "is_admin": True,
            },
        }

    @pytest.fixture
    def mock_context(self, monkeypatch):
        """Create mock context with token."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "admin-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None
        return ctx

    @pytest.mark.asyncio
    async def test_admin_can_access_admin_tools(self, mock_context, admin_profile):
        """Test admin user can access admin-only tools."""

        @require_role([UserRoles.ADMIN])
        async def admin_only_tool(ctx=None, user_profile=None, api_client=None):
            return {"access": "granted", "role": "admin"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "admin-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await admin_only_tool(ctx=mock_context)
            assert result["access"] == "granted"

    @pytest.mark.asyncio
    async def test_admin_can_access_manager_tools(self, mock_context, admin_profile):
        """Test admin user can also access manager tools if allowed."""
        # Admin should be able to access tools that allow either admin or manager
        admin_with_manager = {
            **admin_profile,
            "roles": {
                **admin_profile["roles"],
                "is_manager": True,
                "manager_venues": ["venue-1"],
            },
        }

        @require_role([UserRoles.ADMIN, UserRoles.MANAGER])
        async def admin_or_manager_tool(ctx=None, user_profile=None, api_client=None):
            return {"access": "granted"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "admin-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_with_manager))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await admin_or_manager_tool(ctx=mock_context)
            assert result["access"] == "granted"

    def test_admin_role_extracted_from_is_staff(self, admin_profile):
        """Test admin role is extracted from is_staff flag."""
        roles = extract_user_roles(admin_profile)
        assert UserRoles.ADMIN in roles

    def test_admin_role_extracted_from_is_superuser(self):
        """Test admin role is extracted from is_superuser flag."""
        profile = {"roles": {"is_superuser": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.ADMIN in roles

    def test_admin_role_extracted_from_is_admin(self):
        """Test admin role is extracted from is_admin flag."""
        profile = {"roles": {"is_admin": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.ADMIN in roles


class TestE2EManagerPermissions:
    """E2E tests for manager role permissions."""

    @pytest.fixture
    def manager_profile(self):
        """Create manager user profile."""
        return {
            "id": "manager-123",
            "email": "manager@example.com",
            "roles": {
                "is_manager": True,
                "manager_venues": ["kids-party-zone", "birthday-palace"],
            },
        }

    @pytest.fixture
    def mock_context(self, monkeypatch):
        """Create mock context with token."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "manager-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None
        return ctx

    @pytest.mark.asyncio
    async def test_manager_can_access_own_venues(self, mock_context, manager_profile):
        """Test manager can access tools for their assigned venues."""

        @require_venue_access("venue_slug")
        async def venue_tool(venue_slug, ctx=None, user_profile=None, api_client=None):
            return {"venue": venue_slug, "access": "granted"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "manager-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await venue_tool(venue_slug="kids-party-zone", ctx=mock_context)
            assert result["venue"] == "kids-party-zone"
            assert result["access"] == "granted"

    @pytest.mark.asyncio
    async def test_manager_cannot_access_other_venues(self, mock_context, manager_profile):
        """Test manager cannot access venues they don't manage."""

        @require_venue_access("venue_slug")
        async def venue_tool(venue_slug, ctx=None, user_profile=None, api_client=None):
            return {"venue": venue_slug, "access": "granted"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "manager-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError) as exc_info:
                await venue_tool(venue_slug="other-venue", ctx=mock_context)
            assert "other-venue" in str(exc_info.value)
            assert "don't have permission" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_manager_cannot_access_admin_tools(self, mock_context, manager_profile):
        """Test manager cannot access admin-only tools."""

        @require_role([UserRoles.ADMIN])
        async def admin_only_tool(ctx=None, user_profile=None, api_client=None):
            return {"access": "should not reach"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "manager-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError) as exc_info:
                await admin_only_tool(ctx=mock_context)
            assert "Access denied" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_manager_can_access_manager_tools(self, mock_context, manager_profile):
        """Test manager can access manager role tools."""

        @require_role([UserRoles.MANAGER])
        async def manager_tool(ctx=None, user_profile=None, api_client=None):
            return {"access": "granted", "role": "manager"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "manager-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await manager_tool(ctx=mock_context)
            assert result["access"] == "granted"

    def test_manager_role_extracted_correctly(self, manager_profile):
        """Test manager role is correctly extracted from profile."""
        roles = extract_user_roles(manager_profile)
        assert UserRoles.MANAGER in roles
        assert UserRoles.ADMIN not in roles


class TestE2EPartnerPermissions:
    """E2E tests for partner role permissions."""

    @pytest.fixture
    def partner_profile(self):
        """Create partner user profile."""
        return {
            "id": "partner-123",
            "email": "partner@example.com",
            "roles": {
                "is_partner": True,
                "partner_slug": "awesome-catering",
            },
        }

    @pytest.fixture
    def mock_context(self, monkeypatch):
        """Create mock context with token."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "partner-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None
        return ctx

    @pytest.mark.asyncio
    async def test_partner_can_access_partner_tools(self, mock_context, partner_profile):
        """Test partner can access partner role tools."""

        @require_role([UserRoles.PARTNER])
        async def partner_tool(ctx=None, user_profile=None, api_client=None):
            return {"access": "granted", "role": "partner"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "partner-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=partner_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await partner_tool(ctx=mock_context)
            assert result["access"] == "granted"

    @pytest.mark.asyncio
    async def test_partner_cannot_access_admin_tools(self, mock_context, partner_profile):
        """Test partner cannot access admin-only tools."""

        @require_role([UserRoles.ADMIN])
        async def admin_only_tool(ctx=None, user_profile=None, api_client=None):
            return {"access": "should not reach"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "partner-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=partner_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError) as exc_info:
                await admin_only_tool(ctx=mock_context)
            assert "Access denied" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_partner_cannot_access_manager_tools(self, mock_context, partner_profile):
        """Test partner cannot access manager-only tools."""

        @require_role([UserRoles.MANAGER])
        async def manager_tool(ctx=None, user_profile=None, api_client=None):
            return {"access": "should not reach"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "partner-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=partner_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError) as exc_info:
                await manager_tool(ctx=mock_context)
            assert "Access denied" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_partner_cannot_access_venue_tools(self, mock_context, partner_profile):
        """Test partner cannot access venue-specific tools (not a manager)."""

        @require_venue_access("venue_slug")
        async def venue_tool(venue_slug, ctx=None, user_profile=None, api_client=None):
            return {"access": "should not reach"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "partner-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=partner_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError) as exc_info:
                await venue_tool(venue_slug="any-venue", ctx=mock_context)
            assert "Manager role required" in str(exc_info.value)

    def test_partner_role_extracted_correctly(self, partner_profile):
        """Test partner role is correctly extracted from profile."""
        roles = extract_user_roles(partner_profile)
        assert UserRoles.PARTNER in roles
        assert UserRoles.ADMIN not in roles
        assert UserRoles.MANAGER not in roles


class TestE2ECustomerPermissions:
    """E2E tests for customer role permissions."""

    @pytest.fixture
    def customer_profile(self):
        """Create customer user profile (no special roles)."""
        return {
            "id": "customer-123",
            "email": "customer@example.com",
            "roles": {},  # No special roles = customer
        }

    @pytest.fixture
    def mock_context(self, monkeypatch):
        """Create mock context with token."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "customer-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None
        return ctx

    @pytest.mark.asyncio
    async def test_customer_can_access_customer_tools(self, mock_context, customer_profile):
        """Test customer can access customer role tools."""

        @require_role([UserRoles.CUSTOMER])
        async def customer_tool(ctx=None, user_profile=None, api_client=None):
            return {"access": "granted", "role": "customer"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "customer-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=customer_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await customer_tool(ctx=mock_context)
            assert result["access"] == "granted"

    @pytest.mark.asyncio
    async def test_customer_cannot_access_admin_tools(self, mock_context, customer_profile):
        """Test customer cannot access admin-only tools."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            return {"access": "should not reach"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "customer-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=customer_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError) as exc_info:
                await admin_tool(ctx=mock_context)
            assert "Access denied" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_customer_cannot_access_manager_tools(self, mock_context, customer_profile):
        """Test customer cannot access manager-only tools."""

        @require_role([UserRoles.MANAGER])
        async def manager_tool(ctx=None, user_profile=None, api_client=None):
            return {"access": "should not reach"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "customer-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=customer_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError) as exc_info:
                await manager_tool(ctx=mock_context)
            assert "Access denied" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_customer_cannot_access_partner_tools(self, mock_context, customer_profile):
        """Test customer cannot access partner-only tools."""

        @require_role([UserRoles.PARTNER])
        async def partner_tool(ctx=None, user_profile=None, api_client=None):
            return {"access": "should not reach"}

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "customer-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=customer_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError) as exc_info:
                await partner_tool(ctx=mock_context)
            assert "Access denied" in str(exc_info.value)

    def test_customer_role_is_default(self, customer_profile):
        """Test customer role is the default when no other roles present."""
        roles = extract_user_roles(customer_profile)
        assert roles == [UserRoles.CUSTOMER]

    def test_empty_profile_gives_customer_role(self):
        """Test empty profile defaults to customer role."""
        roles = extract_user_roles({})
        assert roles == [UserRoles.CUSTOMER]


class TestE2EMultipleRoles:
    """E2E tests for users with multiple roles."""

    @pytest.fixture
    def admin_manager_profile(self):
        """Create user profile with both admin and manager roles."""
        return {
            "id": "power-user-123",
            "email": "power@example.com",
            "roles": {
                "is_staff": True,
                "is_manager": True,
                "manager_venues": ["venue-1", "venue-2"],
            },
        }

    @pytest.fixture
    def mock_context(self, monkeypatch):
        """Create mock context with token."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "power-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None
        return ctx

    def test_multiple_roles_extracted(self, admin_manager_profile):
        """Test multiple roles are correctly extracted."""
        roles = extract_user_roles(admin_manager_profile)
        assert UserRoles.ADMIN in roles
        assert UserRoles.MANAGER in roles

    @pytest.mark.asyncio
    async def test_user_can_access_all_allowed_roles(self, mock_context, admin_manager_profile):
        """Test user with multiple roles can access tools requiring any of their roles."""

        @require_role([UserRoles.ADMIN])
        async def admin_tool(ctx=None, user_profile=None, api_client=None):
            return "admin access"

        @require_role([UserRoles.MANAGER])
        async def manager_tool(ctx=None, user_profile=None, api_client=None):
            return "manager access"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "power-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=admin_manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            # Should be able to access both
            result1 = await admin_tool(ctx=mock_context)
            assert result1 == "admin access"

            result2 = await manager_tool(ctx=mock_context)
            assert result2 == "manager access"


class TestE2ERoleBoundaries:
    """E2E tests for role boundary enforcement."""

    @pytest.fixture
    def mock_context(self, monkeypatch):
        """Create mock context with token."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "test-token")
        ctx = MagicMock()
        ctx.get_state.return_value = None
        return ctx

    @pytest.mark.asyncio
    async def test_role_escalation_prevented(self, mock_context):
        """Test that role escalation is prevented."""
        # Customer trying to access admin tool
        customer_profile = {"id": "customer-123", "roles": {}}

        @require_role([UserRoles.ADMIN])
        async def sensitive_admin_tool(ctx=None, user_profile=None, api_client=None):
            return "sensitive data"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "test-token"
            mock_client.get = AsyncMock(return_value=MagicMock(data=customer_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError):
                await sensitive_admin_tool(ctx=mock_context)

    @pytest.mark.asyncio
    async def test_venue_boundary_enforced(self, mock_context, monkeypatch):
        """Test venue access boundaries are strictly enforced."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "test-token-venue")
        manager_profile = {
            "id": "manager-123",
            "roles": {
                "is_manager": True,
                "manager_venues": ["only-this-venue"],
            },
        }

        @require_venue_access("venue_slug")
        async def venue_tool(venue_slug, ctx=None, user_profile=None, api_client=None):
            return f"access to {venue_slug}"

        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "test-token-venue"
            mock_client.get = AsyncMock(return_value=MagicMock(data=manager_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            # Can access own venue
            result = await venue_tool(venue_slug="only-this-venue", ctx=mock_context)
            assert "only-this-venue" in result

            # Cannot access other venues
            with pytest.raises(PermissionError):
                await venue_tool(venue_slug="competitor-venue", ctx=mock_context)

    @pytest.mark.asyncio
    async def test_all_roles_checked_before_access(self, mock_context, monkeypatch):
        """Test all allowed roles are checked before granting access."""

        @require_role([UserRoles.ADMIN, UserRoles.MANAGER, UserRoles.PARTNER])
        async def multi_role_tool(ctx=None, user_profile=None, api_client=None):
            return "access granted"

        # Test with partner only
        partner_profile = {
            "id": "partner-123",
            "roles": {"is_partner": True},
        }

        # Use tokens with different first 16 chars so profile cache keys don't collide
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "tt-multi-partner-x")
        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "tt-multi-partner-x"
            mock_client.get = AsyncMock(return_value=MagicMock(data=partner_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await multi_role_tool(ctx=mock_context)
            assert result == "access granted"

        # Customer should be denied
        customer_profile = {"id": "customer-123", "roles": {}}

        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "tt-multi-customer-x")
        with patch("mcp_server.auth.permissions.BaseAPIClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.access_token = "tt-multi-customer-x"
            mock_client.get = AsyncMock(return_value=MagicMock(data=customer_profile))
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            with pytest.raises(PermissionError):
                await multi_role_tool(ctx=mock_context)
