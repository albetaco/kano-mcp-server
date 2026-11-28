"""Tests for the Mobile API token verifier."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mcp_server.api.client import APIError, AuthenticationError
from mcp_server.api.client import PermissionError as APIPermissionError
from mcp_server.auth.verifier import MobileAPITokenVerifier
from mcp_server.utils.cache import get_profile_cache

MANAGER_PROFILE = {
    "user": {"id": "550e8400-e29b-41d4-a716-446655440000", "email": "manager@example.com"},
    "roles": {"is_manager": True, "is_partner": False, "manager_venues": ["venue-1"]},
}


@pytest.fixture(autouse=True)
async def empty_profile_cache():
    """Start and finish every test with an empty profile cache."""
    await get_profile_cache().clear()
    yield
    await get_profile_cache().clear()


@pytest.fixture
def mobile_api():
    """Replace the Mobile API client the verifier builds, and record how it is used."""
    clients = []

    def build(access_token=None, **kwargs):
        client = MagicMock()
        client.access_token = access_token
        client.get = AsyncMock(return_value=MagicMock(data=MANAGER_PROFILE))
        client.close = AsyncMock()
        clients.append(client)
        return client

    with patch("mcp_server.auth.verifier.BaseAPIClient", side_effect=build) as factory:
        factory.clients = clients
        yield factory


class TestMobileAPITokenVerifier:
    """A bearer token is valid when the Mobile API returns a profile for it."""

    async def test_confirmed_token_carries_user_and_roles(self, mobile_api):
        """The verified token names the user and the roles the Mobile API reports."""
        access = await MobileAPITokenVerifier().verify_token("token-of-a-manager")

        assert access is not None
        assert access.token == "token-of-a-manager"
        assert access.client_id == "550e8400-e29b-41d4-a716-446655440000"
        assert access.scopes == ["manager"]
        assert access.claims["profile"] == MANAGER_PROFILE

    async def test_profile_is_requested_with_the_callers_token(self, mobile_api):
        """The check goes to the profile endpoint as the caller, and the client is closed."""
        await MobileAPITokenVerifier().verify_token("token-of-a-manager")

        client = mobile_api.clients[0]
        assert client.access_token == "token-of-a-manager"
        client.get.assert_awaited_once_with("/auth/user-profile/")
        client.close.assert_awaited_once()

    async def test_token_the_api_does_not_accept_is_rejected(self, mobile_api):
        """A 401 from the Mobile API means the token is not valid."""
        mobile_api.side_effect = None
        mobile_api.return_value.access_token = "expired"
        mobile_api.return_value.get = AsyncMock(side_effect=AuthenticationError("expired"))
        mobile_api.return_value.close = AsyncMock()

        assert await MobileAPITokenVerifier().verify_token("expired") is None

    async def test_forbidden_profile_check_is_not_reported_as_a_bad_token(self, mobile_api):
        """A 403 for the profile check is a fault on the way to the API, not a bad token.

        The profile endpoint answers a bad token with 401 and never with 403.
        A 403 comes from something in between, such as a firewall rule that
        blocks this server. Calling that a bad token would send people to
        reissue tokens that are fine, and no server error would be counted.
        """
        mobile_api.side_effect = None
        mobile_api.return_value.access_token = "token-of-a-manager"
        mobile_api.return_value.get = AsyncMock(side_effect=APIPermissionError("forbidden"))
        mobile_api.return_value.close = AsyncMock()

        with pytest.raises(APIError, match="403"):
            await MobileAPITokenVerifier().verify_token("token-of-a-manager")

    async def test_api_outage_is_not_reported_as_a_bad_token(self, mobile_api):
        """When the Mobile API cannot answer, the error surfaces instead of a rejection."""
        mobile_api.side_effect = None
        mobile_api.return_value.access_token = "token-of-a-manager"
        mobile_api.return_value.get = AsyncMock(side_effect=APIError("Network error"))
        mobile_api.return_value.close = AsyncMock()

        with pytest.raises(APIError):
            await MobileAPITokenVerifier().verify_token("token-of-a-manager")

    async def test_empty_token_is_rejected_without_a_call(self, mobile_api):
        """An empty bearer value never reaches the Mobile API."""
        assert await MobileAPITokenVerifier().verify_token("") is None
        assert mobile_api.clients == []
