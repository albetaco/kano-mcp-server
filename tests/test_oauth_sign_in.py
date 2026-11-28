"""OAuth sign-in on the hosted server.

A user's MCP client sends an OAuth access token that Django issued for this
server. The server never sends that token to the Mobile API. It exchanges it
for a short-lived Mobile API token of the same user and uses that one.
"""

from contextlib import asynccontextmanager
from unittest.mock import patch

import httpx
import pytest

from mcp_server import main
from mcp_server.api.client import (
    APIError,
    APIResponse,
    AuthenticationError,
    BaseAPIClient,
    InvalidRequestError,
)
from mcp_server.api.client import PermissionError as APIPermissionError
from mcp_server.auth.verifier import MobileAPITokenVerifier
from mcp_server.config import settings

JSON_HEADERS = {
    "content-type": "application/json",
    "accept": "application/json, text/event-stream",
}
EXCHANGE_CREDENTIAL = "kpst_exchange-credential-of-the-mcp-server"
OAUTH_TOKEN = "oauth-access-token-of-a-manager"
API_TOKEN = "short-lived-api-token-of-the-manager"
MANAGER_PROFILE = {
    "user": {"id": "manager-1"},
    "roles": {"is_manager": True, "manager_venues": ["party-palace"]},
    "auth": {"kind": "user", "scopes": []},
}
SERVICE_PROFILE = {
    "user": {"id": "service-token:1"},
    "roles": {"is_admin": True, "is_manager": False, "is_partner": False},
    "auth": {"kind": "service_token", "scopes": ["admin:read"]},
}


def rpc(method, params=None):
    body = {"jsonrpc": "2.0", "id": 1, "method": method}
    if params is not None:
        body["params"] = params
    return body


def bearer(token):
    return {**JSON_HEADERS, "authorization": f"Bearer {token}"}


@pytest.fixture
def mobile_api():
    """Stand in for the Mobile API, including its token exchange."""
    calls = []
    state = {"exchange": "ok"}

    async def fake_request(self, method, endpoint, data=None, **kwargs):
        calls.append((self.access_token, method, endpoint, data))
        if endpoint == "/auth/mcp/exchange/":
            if self.access_token != EXCHANGE_CREDENTIAL or state["exchange"] == "forbidden":
                raise APIPermissionError("This token may not exchange tokens.")
            if state["exchange"] == "down":
                raise APIError("Network error after 1 attempts")
            if data.get("subject_token") != OAUTH_TOKEN:
                raise InvalidRequestError("The token is not valid for this server.")
            return APIResponse(data={"access_token": API_TOKEN, "expires_in": 300})
        if endpoint == "/auth/user-profile/":
            if self.access_token == API_TOKEN:
                return APIResponse(data=MANAGER_PROFILE)
            if self.access_token == "kpst_admin-service-token":
                return APIResponse(data=SERVICE_PROFILE)
            raise AuthenticationError("Authentication failed. Invalid or expired token.")
        if endpoint == "/manager/venues/":
            return APIResponse(data={"results": [{"name": "Party Palace", "slug": "party-palace"}]})
        raise APIError(f"Unexpected endpoint in test: {endpoint}")

    with patch.object(BaseAPIClient, "_request", fake_request):
        yield {"calls": calls, "state": state}


@pytest.fixture
def hosted_with_oauth(monkeypatch, mobile_api):
    """Hosted mode with OAuth sign-in configured."""
    monkeypatch.setattr(settings, "transport", "http")
    monkeypatch.setattr(settings, "public_url", "https://mcp.kanoparty.gr")
    monkeypatch.setattr(settings, "oauth_issuer", "https://www.kanoparty.gr/o")
    monkeypatch.setattr(settings, "exchange_token", EXCHANGE_CREDENTIAL)
    monkeypatch.setattr(main.mcp, "auth", main.build_auth())

    @asynccontextmanager
    async def serve():
        app = main.build_http_app()
        transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="https://mcp.kanoparty.gr", timeout=5
            ) as client:
                yield client

    return serve


# The same session-wide event loop as tests/test_hosted_mode.py: FastMCP's
# task worker stays bound to the loop the server first started in.
one_event_loop = pytest.mark.asyncio(scope="session")


@one_event_loop
class TestDiscovery:
    """How an MCP client learns where to sign in."""

    async def test_refusal_points_to_the_resource_metadata(self, hosted_with_oauth):
        """A 401 names the metadata document, which is what starts sign-in in a client."""
        async with hosted_with_oauth() as client:
            response = await client.post("/mcp", headers=JSON_HEADERS, json=rpc("tools/list"))

            assert response.status_code == 401
            assert (
                'resource_metadata="https://mcp.kanoparty.gr/.well-known/oauth-protected-resource/mcp"'
                in response.headers["www-authenticate"]
            )

    async def test_resource_metadata_names_the_authorization_server(self, hosted_with_oauth):
        """The metadata document says which server issues tokens for this one."""
        async with hosted_with_oauth() as client:
            response = await client.get("/.well-known/oauth-protected-resource/mcp")

            assert response.status_code == 200
            metadata = response.json()
            assert metadata["resource"] == "https://mcp.kanoparty.gr/mcp"
            assert metadata["authorization_servers"] == ["https://www.kanoparty.gr/o"]

    async def test_health_still_needs_no_token(self, hosted_with_oauth):
        """The load balancer's check is not affected."""
        async with hosted_with_oauth() as client:
            assert (await client.get("/health")).status_code == 200


@one_event_loop
class TestOAuthToken:
    """What happens to the token an MCP client sends."""

    async def test_tool_call_reaches_the_mobile_api_with_the_exchanged_token(
        self, hosted_with_oauth, mobile_api
    ):
        """The Mobile API sees the short-lived token and never the client's token."""
        async with hosted_with_oauth() as client:
            response = await client.post(
                "/mcp",
                headers=bearer(OAUTH_TOKEN),
                json=rpc("tools/call", {"name": "list_my_venues", "arguments": {}}),
            )

            assert response.status_code == 200
            assert "Party Palace" in response.json()["result"]["content"][0]["text"]
            api_calls = [call for call in mobile_api["calls"] if call[2] != "/auth/mcp/exchange/"]
            assert api_calls
            assert all(token == API_TOKEN for token, _, _, _ in api_calls)

    async def test_exchange_sends_the_token_and_this_servers_address(
        self, hosted_with_oauth, mobile_api
    ):
        """The exchange names the server the token must be bound to, with the server's own credential."""
        async with hosted_with_oauth() as client:
            await client.post("/mcp", headers=bearer(OAUTH_TOKEN), json=rpc("tools/list"))

            exchanges = [call for call in mobile_api["calls"] if call[2] == "/auth/mcp/exchange/"]
            assert exchanges[0] == (
                EXCHANGE_CREDENTIAL,
                "POST",
                "/auth/mcp/exchange/",
                {"subject_token": OAUTH_TOKEN, "resource": "https://mcp.kanoparty.gr/mcp"},
            )

    async def test_exchange_is_reused_while_the_api_token_lasts(
        self, hosted_with_oauth, mobile_api
    ):
        """Two calls with the same token cost one exchange."""
        async with hosted_with_oauth() as client:
            await client.post("/mcp", headers=bearer(OAUTH_TOKEN), json=rpc("tools/list"))
            await client.post("/mcp", headers=bearer(OAUTH_TOKEN), json=rpc("tools/list"))

            exchanges = [call for call in mobile_api["calls"] if call[2] == "/auth/mcp/exchange/"]
            assert len(exchanges) == 1

    async def test_token_the_exchange_refuses_gets_401(self, hosted_with_oauth):
        """An unknown, expired or revoked OAuth token is refused."""
        async with hosted_with_oauth() as client:
            response = await client.post(
                "/mcp", headers=bearer("revoked-oauth-token"), json=rpc("tools/list")
            )

            assert response.status_code == 401

    async def test_misconfigured_exchange_is_a_server_error(self, hosted_with_oauth, mobile_api):
        """If Django refuses this server's own credential, that is a fault, not a bad user token."""
        mobile_api["state"]["exchange"] = "forbidden"
        async with hosted_with_oauth() as client:
            response = await client.post(
                "/mcp", headers=bearer(OAUTH_TOKEN), json=rpc("tools/list")
            )

            assert response.status_code >= 500

    async def test_exchange_outage_is_a_server_error(self, hosted_with_oauth, mobile_api):
        """An outage of the exchange does not tell a user that their sign-in is bad."""
        mobile_api["state"]["exchange"] = "down"
        async with hosted_with_oauth() as client:
            response = await client.post(
                "/mcp", headers=bearer(OAUTH_TOKEN), json=rpc("tools/list")
            )

            assert response.status_code >= 500


@one_event_loop
class TestServiceTokensNextToOAuth:
    """Service tokens keep working on the same endpoint."""

    async def test_service_token_is_not_exchanged(self, hosted_with_oauth, mobile_api):
        """A service token goes to the profile check as before."""
        async with hosted_with_oauth() as client:
            response = await client.post(
                "/mcp", headers=bearer("kpst_admin-service-token"), json=rpc("tools/list")
            )

            assert response.status_code == 200
            names = {tool["name"] for tool in response.json()["result"]["tools"]}
            assert "get_platform_statistics" in names
            assert not [call for call in mobile_api["calls"] if call[2] == "/auth/mcp/exchange/"]


class TestBuildAuthWithOAuth:
    """When the server offers OAuth sign-in."""

    def test_no_issuer_means_token_check_only(self, monkeypatch):
        """Without an issuer the server checks tokens and publishes no sign-in metadata."""
        monkeypatch.setattr(settings, "transport", "http")
        monkeypatch.setattr(settings, "oauth_issuer", None)

        assert isinstance(main.build_auth(), MobileAPITokenVerifier)

    def test_issuer_without_the_rest_stops_the_server(self, monkeypatch):
        """Half a configuration would offer a sign-in that cannot finish."""
        monkeypatch.setattr(settings, "transport", "http")
        monkeypatch.setattr(settings, "oauth_issuer", "https://www.kanoparty.gr/o")
        monkeypatch.setattr(settings, "public_url", None)
        monkeypatch.setattr(settings, "exchange_token", None)

        with pytest.raises(ValueError, match="KANOPARTY_PUBLIC_URL"):
            main.build_auth()
