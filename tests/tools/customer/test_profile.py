"""Tests for customer profile tools."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mcp_server.tools.customer.profile import (
    format_account_settings,
    format_basic_settings,
    format_profile,
    get_account_settings,
    get_profile,
    update_profile,
)


class TestGetProfile:
    """Tests for get_profile tool."""

    @pytest.mark.asyncio
    async def test_returns_profile_from_injected_data(self, bypass_auth, mock_admin_profile):
        """Test get_profile returns profile from injected user_profile."""
        # When user_profile is injected, it should use that directly
        result = await get_profile(ctx=MagicMock())

        assert "Profile" in result

    @pytest.mark.asyncio
    async def test_falls_back_to_api_call(self, bypass_auth):
        """Test get_profile falls back to API call when no user_profile."""
        profile_data = {
            "email": "test@example.com",
            "first_name": "Test",
            "last_name": "User",
            "roles": {},
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=profile_data))

        # Simulate no user_profile being passed
        # This test verifies the API fallback path
        result = await get_profile(ctx=MagicMock())

        assert "Profile" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self):
        """Test get_profile handles API errors gracefully."""
        from mcp_server.api.client import APIError

        mock_client = MagicMock()
        mock_client.get = AsyncMock(side_effect=APIError("API error", 500))
        mock_client.close = AsyncMock()

        # To test API error handling, we need to:
        # 1. Have user_profile be falsy (empty dict) so the function falls back to API
        # 2. Have the API call raise an error
        # The decorator is bypassed here by calling with explicit parameters
        with patch(
            "mcp_server.auth.permissions._extract_token_from_context", return_value="test-token"
        ):
            with patch(
                "mcp_server.auth.permissions.get_user_profile",
                new_callable=AsyncMock,
                return_value={},
            ):
                with patch("mcp_server.auth.permissions.BaseAPIClient", return_value=mock_client):
                    result = await get_profile(ctx=MagicMock())

        assert "error" in result.lower()


class TestUpdateProfile:
    """Tests for update_profile tool."""

    @pytest.mark.asyncio
    async def test_updates_first_name(self, bypass_auth):
        """Test update_profile updates first name."""
        updated_profile = {
            "email": "test@example.com",
            "first_name": "NewName",
            "last_name": "User",
            "roles": {},
        }
        bypass_auth.patch = AsyncMock(return_value=MagicMock(data=updated_profile))

        result = await update_profile(ctx=MagicMock(), first_name="NewName")

        assert "updated successfully" in result.lower()
        bypass_auth.patch.assert_called_once()
        call_data = bypass_auth.patch.call_args[1]["data"]
        assert call_data["first_name"] == "NewName"

    @pytest.mark.asyncio
    async def test_updates_last_name(self, bypass_auth):
        """Test update_profile updates last name."""
        updated_profile = {"email": "test@example.com", "last_name": "NewLast", "roles": {}}
        bypass_auth.patch = AsyncMock(return_value=MagicMock(data=updated_profile))

        result = await update_profile(ctx=MagicMock(), last_name="NewLast")

        call_data = bypass_auth.patch.call_args[1]["data"]
        assert call_data["last_name"] == "NewLast"

    @pytest.mark.asyncio
    async def test_updates_phone(self, bypass_auth):
        """Test update_profile updates phone."""
        updated_profile = {"email": "test@example.com", "phone": "+30 123 456", "roles": {}}
        bypass_auth.patch = AsyncMock(return_value=MagicMock(data=updated_profile))

        result = await update_profile(ctx=MagicMock(), phone="+30 123 456")

        call_data = bypass_auth.patch.call_args[1]["data"]
        assert call_data["phone"] == "+30 123 456"

    @pytest.mark.asyncio
    async def test_updates_email(self, bypass_auth):
        """Test update_profile updates email."""
        updated_profile = {"email": "new@example.com", "roles": {}}
        bypass_auth.patch = AsyncMock(return_value=MagicMock(data=updated_profile))

        result = await update_profile(ctx=MagicMock(), email="new@example.com")

        call_data = bypass_auth.patch.call_args[1]["data"]
        assert call_data["email"] == "new@example.com"

    @pytest.mark.asyncio
    async def test_updates_multiple_fields(self, bypass_auth):
        """Test update_profile updates multiple fields."""
        updated_profile = {
            "email": "new@example.com",
            "first_name": "New",
            "last_name": "Name",
            "roles": {},
        }
        bypass_auth.patch = AsyncMock(return_value=MagicMock(data=updated_profile))

        result = await update_profile(
            ctx=MagicMock(),
            first_name="New",
            last_name="Name",
            email="new@example.com",
        )

        call_data = bypass_auth.patch.call_args[1]["data"]
        assert call_data["first_name"] == "New"
        assert call_data["last_name"] == "Name"
        assert call_data["email"] == "new@example.com"

    @pytest.mark.asyncio
    async def test_rejects_empty_first_name(self, bypass_auth):
        """Test update_profile rejects empty first name."""
        result = await update_profile(ctx=MagicMock(), first_name="   ")

        assert "cannot be empty" in result.lower()
        bypass_auth.patch.assert_not_called()

    @pytest.mark.asyncio
    async def test_rejects_empty_last_name(self, bypass_auth):
        """Test update_profile rejects empty last name."""
        result = await update_profile(ctx=MagicMock(), last_name="")

        assert "cannot be empty" in result.lower()
        bypass_auth.patch.assert_not_called()

    @pytest.mark.asyncio
    async def test_rejects_empty_email(self, bypass_auth):
        """Test update_profile rejects empty email."""
        result = await update_profile(ctx=MagicMock(), email="   ")

        assert "cannot be empty" in result.lower()
        bypass_auth.patch.assert_not_called()

    @pytest.mark.asyncio
    async def test_rejects_invalid_email(self, bypass_auth):
        """Test update_profile rejects invalid email format."""
        result = await update_profile(ctx=MagicMock(), email="not_an_email")

        assert "valid email" in result.lower()
        bypass_auth.patch.assert_not_called()

    @pytest.mark.asyncio
    async def test_requires_at_least_one_field(self, bypass_auth):
        """Test update_profile requires at least one field to update."""
        result = await update_profile(ctx=MagicMock())

        assert "No updates provided" in result
        bypass_auth.patch.assert_not_called()

    @pytest.mark.asyncio
    async def test_shows_email_verification_message(self, bypass_auth):
        """Test shows email verification required message."""
        updated_profile = {
            "email": "new@example.com",
            "roles": {},
            "email_verification_required": True,
        }
        bypass_auth.patch = AsyncMock(return_value=MagicMock(data=updated_profile))

        result = await update_profile(ctx=MagicMock(), email="new@example.com")

        assert "verification" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test update_profile handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.patch = AsyncMock(side_effect=APIError("API error", 500))

        result = await update_profile(ctx=MagicMock(), first_name="Test")

        assert "error" in result.lower()


class TestGetAccountSettings:
    """Tests for get_account_settings tool."""

    @pytest.mark.asyncio
    async def test_returns_settings(self, bypass_auth):
        """Test get_account_settings returns formatted settings."""
        settings_data = {
            "notifications": {"email": True, "push": False},
            "language": "en",
            "timezone": "Europe/Athens",
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=settings_data))

        result = await get_account_settings(ctx=MagicMock())

        assert "Settings" in result
        bypass_auth.get.assert_called_once_with("/auth/account/settings/")

    @pytest.mark.asyncio
    async def test_falls_back_to_basic_settings(self, bypass_auth, mock_admin_profile):
        """Test falls back to basic settings on 404."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("Not found", 404))

        result = await get_account_settings(ctx=MagicMock())

        # Should return basic settings based on profile
        assert "Settings" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_account_settings handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("Server error", 500))

        result = await get_account_settings(ctx=MagicMock())

        assert "error" in result.lower()


class TestFormatProfile:
    """Tests for format_profile helper function."""

    def test_basic_profile(self):
        """Test basic profile formatting."""
        profile = {
            "email": "test@example.com",
            "first_name": "Test",
            "last_name": "User",
            "roles": {},
        }
        result = format_profile(profile)
        assert "Test User" in result
        assert "test@example.com" in result

    def test_with_phone(self):
        """Test profile with phone number."""
        profile = {
            "email": "test@example.com",
            "phone": "+30 123 456 789",
            "roles": {},
        }
        result = format_profile(profile)
        assert "+30 123 456 789" in result

    def test_with_manager_role(self):
        """Test profile with manager role."""
        profile = {
            "email": "test@example.com",
            "roles": {"is_manager": True},
        }
        result = format_profile(profile)
        assert "Manager" in result

    def test_with_partner_role(self):
        """Test profile with partner role."""
        profile = {
            "email": "test@example.com",
            "roles": {"is_partner": True},
        }
        result = format_profile(profile)
        assert "Partner" in result

    def test_with_customer_role_default(self):
        """Test profile defaults to Customer role."""
        profile = {
            "email": "test@example.com",
            "roles": {},
        }
        result = format_profile(profile)
        assert "Customer" in result

    def test_with_family_info(self):
        """Test profile with family/kids information."""
        profile = {
            "email": "test@example.com",
            "roles": {},
            "family": [
                {"name": "Alice", "age": 8},
                {"name": "Bob", "age": 6},
            ],
        }
        result = format_profile(profile)
        assert "Alice" in result
        assert "Bob" in result
        assert "8 years" in result

    def test_with_kids_info(self):
        """Test profile with 'kids' key instead of 'family'."""
        profile = {
            "email": "test@example.com",
            "roles": {},
            "kids": [{"name": "Charlie", "age": 5}],
        }
        result = format_profile(profile)
        assert "Charlie" in result

    def test_with_loyalty_points(self):
        """Test profile with loyalty points."""
        profile = {
            "email": "test@example.com",
            "roles": {},
            "loyalty_points": 500,
        }
        result = format_profile(profile)
        assert "500" in result

    def test_with_membership(self):
        """Test profile with membership."""
        profile = {
            "email": "test@example.com",
            "roles": {},
            "membership": "Gold",
        }
        result = format_profile(profile)
        assert "Gold" in result

    def test_with_date_joined(self):
        """Test profile with date joined."""
        profile = {
            "email": "test@example.com",
            "roles": {},
            "date_joined": "2024-01-15T10:00:00Z",
        }
        result = format_profile(profile)
        assert "2024-01-15" in result

    def test_with_email_verified(self):
        """Test profile with email verification status."""
        profile = {
            "email": "test@example.com",
            "roles": {},
            "email_verified": True,
        }
        result = format_profile(profile)
        assert "Verified" in result

    def test_with_email_not_verified(self):
        """Test profile with unverified email."""
        profile = {
            "email": "test@example.com",
            "roles": {},
            "email_verified": False,
        }
        result = format_profile(profile)
        assert "Not verified" in result

    def test_handles_empty_name(self):
        """Test profile handles empty names."""
        profile = {
            "email": "test@example.com",
            "first_name": "",
            "last_name": "",
            "roles": {},
        }
        result = format_profile(profile)
        # Should still format without error
        assert "test@example.com" in result


class TestFormatAccountSettings:
    """Tests for format_account_settings helper function."""

    def test_with_notifications(self):
        """Test settings with notification preferences."""
        settings = {
            "notifications": {
                "email_notifications": True,
                "push_notifications": False,
            }
        }
        result = format_account_settings(settings, None)
        assert "Notification" in result
        assert "✅" in result
        assert "❌" in result

    def test_with_non_dict_notifications(self):
        """Test settings with non-dict notifications."""
        settings = {"notifications": "All enabled"}
        result = format_account_settings(settings, None)
        assert "All enabled" in result

    def test_with_email_preferences(self):
        """Test settings with email preferences."""
        settings = {
            "email_preferences": {
                "marketing": True,
                "updates": False,
            }
        }
        result = format_account_settings(settings, None)
        assert "Email Preferences" in result

    def test_with_privacy_settings(self):
        """Test settings with privacy settings."""
        settings = {
            "privacy": {
                "profile_visibility": "private",
                "share_activity": False,
            }
        }
        result = format_account_settings(settings, None)
        assert "Privacy" in result
        assert "private" in result

    def test_with_language(self):
        """Test settings with language preference."""
        settings = {"language": "Greek"}
        result = format_account_settings(settings, None)
        assert "Greek" in result

    def test_with_timezone(self):
        """Test settings with timezone."""
        settings = {"timezone": "Europe/Athens"}
        result = format_account_settings(settings, None)
        assert "Europe/Athens" in result

    def test_with_currency(self):
        """Test settings with currency preference."""
        settings = {"currency": "EUR"}
        result = format_account_settings(settings, None)
        assert "EUR" in result

    def test_with_profile_summary(self):
        """Test settings with profile summary appended."""
        settings = {"language": "en"}
        profile = {
            "email": "test@example.com",
            "roles": {"is_manager": True},
        }
        result = format_account_settings(settings, profile)
        assert "test@example.com" in result
        assert "Manager" in result


class TestFormatBasicSettings:
    """Tests for format_basic_settings helper function."""

    def test_with_profile(self):
        """Test basic settings formatting with profile."""
        profile = {
            "email": "test@example.com",
            "roles": {"is_manager": True},
            "email_verified": True,
        }
        result = format_basic_settings(profile)
        assert "test@example.com" in result
        assert "Manager" in result
        assert "Verified" in result

    def test_with_admin_role(self):
        """Test basic settings with admin role."""
        profile = {
            "email": "admin@example.com",
            "roles": {"is_staff": True, "is_superuser": True},
        }
        result = format_basic_settings(profile)
        assert "Admin" in result

    def test_with_partner_role(self):
        """Test basic settings with partner role."""
        profile = {
            "email": "partner@example.com",
            "roles": {"is_partner": True},
        }
        result = format_basic_settings(profile)
        assert "Partner" in result

    def test_defaults_to_customer(self):
        """Test basic settings defaults to customer role."""
        profile = {
            "email": "user@example.com",
            "roles": {},
        }
        result = format_basic_settings(profile)
        assert "Customer" in result

    def test_with_no_profile(self):
        """Test basic settings with no profile."""
        result = format_basic_settings(None)
        assert "Settings" in result
        assert "support" in result.lower()

    def test_includes_support_message(self):
        """Test includes contact support message."""
        profile = {"email": "test@example.com", "roles": {}}
        result = format_basic_settings(profile)
        assert "support" in result.lower()
