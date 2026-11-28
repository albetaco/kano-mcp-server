"""Tests for the customer profile tools."""

import inspect
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mcp_server.api.client import APIError
from mcp_server.tools.customer.profile import get_profile, update_profile
from tests.tools.customer.samples import account, answers


class TestGetProfile:
    """get_profile shows the signed-in user's own account."""

    @pytest.mark.asyncio
    async def test_reads_the_account(self, as_customer):
        as_customer.get = answers(account())

        await get_profile(ctx=MagicMock())

        as_customer.get.assert_called_once_with("/auth/account/")

    @pytest.mark.asyncio
    async def test_shows_name_email_phone_and_completion(self, as_customer):
        as_customer.get = answers(account())

        result = await get_profile(ctx=MagicMock())

        assert "Anna Parent" in result
        assert "parent@example.com" in result
        assert "+306944000111" in result
        assert "100%" in result
        assert "customer" in result

    @pytest.mark.asyncio
    async def test_missing_phone_reads_not_set(self, as_customer):
        as_customer.get = answers(account(phone=""))

        result = await get_profile(ctx=MagicMock())

        assert "Phone: not set" in result
        assert "67%" in result

    @pytest.mark.asyncio
    async def test_roles_come_from_the_signed_in_profile(self, bypass_auth):
        """The fixture profile is an admin who also manages two venues and is a partner."""
        bypass_auth.get = answers(account())

        result = await get_profile(ctx=MagicMock())

        assert "admin" in result
        assert "manager of 2 venues" in result
        assert "partner" in result

    @pytest.mark.asyncio
    async def test_failure_of_the_api_is_reported(self, as_customer):
        as_customer.get = AsyncMock(side_effect=APIError("API request failed: 500"))

        result = await get_profile(ctx=MagicMock())

        assert "Anna" not in result
        assert "error" in result.lower()


class TestUpdateProfile:
    """update_profile changes the name and the phone."""

    def test_email_is_not_a_parameter(self):
        """The API ignores an email. A parameter for it would report a change that did not happen."""
        assert "email" not in inspect.signature(update_profile).parameters

    @pytest.mark.asyncio
    async def test_only_the_given_fields_are_sent(self, as_customer):
        as_customer.patch = answers(account(first_name="Anne"))

        with patch(
            "mcp_server.tools.customer.profile.invalidate_profile_cache", new_callable=AsyncMock
        ):
            await update_profile(ctx=MagicMock(), first_name=" Anne ")

        as_customer.patch.assert_called_once_with("/auth/account/", data={"first_name": "Anne"})

    @pytest.mark.asyncio
    async def test_all_fields_are_sent_trimmed(self, as_customer):
        as_customer.patch = answers(account())

        with patch(
            "mcp_server.tools.customer.profile.invalidate_profile_cache", new_callable=AsyncMock
        ):
            await update_profile(
                ctx=MagicMock(), first_name="Anna", last_name=" Parent", phone=" +306944000111 "
            )

        as_customer.patch.assert_called_once_with(
            "/auth/account/",
            data={"first_name": "Anna", "last_name": "Parent", "phone": "+306944000111"},
        )

    @pytest.mark.asyncio
    async def test_phone_can_be_cleared(self, as_customer):
        as_customer.patch = answers(account(phone=""))

        with patch(
            "mcp_server.tools.customer.profile.invalidate_profile_cache", new_callable=AsyncMock
        ):
            await update_profile(ctx=MagicMock(), phone="")

        as_customer.patch.assert_called_once_with("/auth/account/", data={"phone": ""})

    @pytest.mark.asyncio
    async def test_nothing_to_change_is_not_sent(self, as_customer):
        result = await update_profile(ctx=MagicMock())

        as_customer.patch.assert_not_called()
        assert "at least one" in result

    @pytest.mark.asyncio
    async def test_blank_name_is_not_sent(self, as_customer):
        result = await update_profile(ctx=MagicMock(), first_name="  ")

        as_customer.patch.assert_not_called()
        assert "First name cannot be empty" in result

    @pytest.mark.asyncio
    async def test_blank_last_name_is_not_sent(self, as_customer):
        result = await update_profile(ctx=MagicMock(), last_name="")

        as_customer.patch.assert_not_called()
        assert "Last name cannot be empty" in result

    @pytest.mark.asyncio
    async def test_answer_shows_the_account_after_the_change(self, as_customer):
        as_customer.patch = answers(account(first_name="Anne"))

        with patch(
            "mcp_server.tools.customer.profile.invalidate_profile_cache", new_callable=AsyncMock
        ):
            result = await update_profile(ctx=MagicMock(), first_name="Anne")

        assert "Anne Parent" in result
        assert "updated" in result.lower()

    @pytest.mark.asyncio
    async def test_cached_profile_is_dropped_after_a_change(self, as_customer):
        """The next tool call must read the new name, not the cached one."""
        as_customer.patch = answers(account(first_name="Anne"))

        with patch(
            "mcp_server.tools.customer.profile.invalidate_profile_cache", new_callable=AsyncMock
        ) as invalidate:
            await update_profile(ctx=MagicMock(), first_name="Anne")

        invalidate.assert_awaited_once_with("customer-jwt")

    @pytest.mark.asyncio
    async def test_cache_is_kept_when_the_change_failed(self, as_customer):
        as_customer.patch = AsyncMock(
            side_effect=APIError("API request failed: 400 - {'phone': ['Invalid phone.']}")
        )

        with patch(
            "mcp_server.tools.customer.profile.invalidate_profile_cache", new_callable=AsyncMock
        ) as invalidate:
            result = await update_profile(ctx=MagicMock(), phone="12")

        invalidate.assert_not_awaited()
        assert "Invalid phone." in result
        assert "updated" not in result.lower()
