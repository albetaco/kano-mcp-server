"""Tests for the hosted HTTP mode: one server, many callers, each with a token."""

from contextlib import asynccontextmanager
from unittest.mock import MagicMock, patch

import httpx
import pytest

from mcp_server import main
from mcp_server.api.client import APIError, APIResponse, AuthenticationError, BaseAPIClient
from mcp_server.auth.verifier import MobileAPITokenVerifier
from mcp_server.auth.visibility import RoleToolFilter
from mcp_server.config import settings
from mcp_server.utils.cache import get_profile_cache

# FastMCP's lifespan starts an in-memory task worker that stays bound to the
# event loop it first ran in. One loop for the whole test session lets every
# test that starts the server do so, in this file and in others.
one_event_loop = pytest.mark.asyncio(scope="session")

JSON_HEADERS = {
    "content-type": "application/json",
    "accept": "application/json, text/event-stream",
}
PROFILES = {
    "manager-token": {
        "user": {"id": "manager-1"},
        "roles": {"is_manager": True, "manager_venues": ["party-palace"]},
    },
    "customer-token": {"user": {"id": "customer-1"}, "roles": {}},
    "partner-token": {
        "user": {"id": "partner-1"},
        "roles": {"is_partner": True, "partner_slug": "cakes"},
    },
    "admin-service-token": {
        "user": {"id": "service-token:1"},
        "roles": {"is_admin": True, "is_manager": False, "is_partner": False},
        "auth": {"kind": "service_token", "scopes": ["admin:read"]},
    },
}


def rpc(method, params=None, request_id=1):
    """Build a JSON-RPC request body."""
    body = {"jsonrpc": "2.0", "id": request_id, "method": method}
    if params is not None:
        body["params"] = params
    return body


def bearer(token):
    """Build request headers that carry a bearer token."""
    return {**JSON_HEADERS, "authorization": f"Bearer {token}"}


@pytest.fixture
def mobile_api():
    """Stand in for the Mobile API and record which token each call carried."""
    calls = []
    state = {"down": False}

    async def fake_request(self, method, endpoint, **kwargs):
        calls.append((self.access_token, method, endpoint))
        if state["down"]:
            raise APIError("Network error after 1 attempts")
        profile = PROFILES.get(self.access_token)
        if profile is None:
            raise AuthenticationError("Authentication failed. Invalid or expired token.")
        if endpoint == "/auth/user-profile/":
            return APIResponse(data=profile)
        if endpoint == "/manager/venues/":
            return APIResponse(
                data={"results": [{"name": "Party Palace", "slug": "party-palace"}], "count": 1}
            )
        raise APIError(f"Unexpected endpoint in test: {endpoint}")

    with patch.object(BaseAPIClient, "_request", fake_request):
        yield {"calls": calls, "state": state}


@pytest.fixture
def hosted(monkeypatch, mobile_api):
    """Configure hosted mode and return a function that opens a client to the server.

    The client is opened inside the test, so the server's lifespan starts and
    stops in the test's own task.
    """
    monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "token-from-the-environment")
    monkeypatch.setattr(settings, "transport", "http")
    monkeypatch.setattr(main.mcp, "auth", main.build_auth())

    @asynccontextmanager
    async def serve():
        await get_profile_cache().clear()
        app = main.build_http_app()
        transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://mcp.test", timeout=5
            ) as client:
                yield client
        await get_profile_cache().clear()

    return serve


class TestBuildAuth:
    """Which transports check a bearer token."""

    def test_stdio_mode_has_no_token_check(self, monkeypatch):
        """A local stdio server has no HTTP requests to check."""
        monkeypatch.setattr(settings, "transport", "stdio")

        assert main.build_auth() is None

    def test_hosted_mode_checks_tokens_with_the_mobile_api(self, monkeypatch):
        """A hosted server checks every request with the Mobile API."""
        monkeypatch.setattr(settings, "transport", "http")

        assert isinstance(main.build_auth(), MobileAPITokenVerifier)


@one_event_loop
class TestHealthRoute:
    """The load balancer's health check."""

    async def test_health_needs_no_token(self, hosted, mobile_api):
        """GET /health answers 200 without a token and without calling the Mobile API."""
        async with hosted() as client:
            response = await client.get("/health")

            assert response.status_code == 200
            assert response.json() == {"status": "ok"}
            assert mobile_api["calls"] == []


@one_event_loop
class TestTokenIsRequired:
    """No request reaches a tool without a token the Mobile API accepts."""

    async def test_request_without_token_gets_401(self, hosted, mobile_api):
        """A request with no Authorization header is refused."""
        async with hosted() as client:
            response = await client.post("/mcp", headers=JSON_HEADERS, json=rpc("tools/list"))

            assert response.status_code == 401
            assert response.headers["www-authenticate"].startswith("Bearer")
            assert mobile_api["calls"] == []

    async def test_request_with_rejected_token_gets_401(self, hosted):
        """A token the Mobile API does not know is refused."""
        async with hosted() as client:
            response = await client.post(
                "/mcp", headers=bearer("revoked-token"), json=rpc("tools/list")
            )

            assert response.status_code == 401

    async def test_environment_token_is_never_used(self, hosted, mobile_api):
        """A token in the server's environment gives no caller any access."""
        async with hosted() as client:
            await client.post("/mcp", headers=JSON_HEADERS, json=rpc("tools/list"))
            await client.post("/mcp", headers=bearer("revoked-token"), json=rpc("tools/list"))

            used = {token for token, _, _ in mobile_api["calls"]}
            assert "token-from-the-environment" not in used

    async def test_mobile_api_outage_is_a_server_error(self, hosted, mobile_api):
        """When the Mobile API is down the caller sees a server error, not a bad token."""
        async with hosted() as client:
            mobile_api["state"]["down"] = True

            response = await client.post(
                "/mcp", headers=bearer("manager-token"), json=rpc("tools/list")
            )

            assert response.status_code >= 500


@one_event_loop
class TestToolCalls:
    """Tools act as the caller, and only as the caller."""

    async def test_tool_reaches_the_mobile_api_with_the_callers_token(self, hosted, mobile_api):
        """A manager's call to list_my_venues carries the manager's own token."""
        async with hosted() as client:
            response = await client.post(
                "/mcp",
                headers=bearer("manager-token"),
                json=rpc("tools/call", {"name": "list_my_venues", "arguments": {}}),
            )

            assert response.status_code == 200
            result = response.json()["result"]
            assert result.get("isError") is not True
            assert "Party Palace" in result["content"][0]["text"]
            assert ("manager-token", "GET", "/manager/venues/") in mobile_api["calls"]

    async def test_second_caller_does_not_inherit_the_first_callers_role(self, hosted, mobile_api):
        """A customer who calls after a manager is still a customer."""
        async with hosted() as client:
            call = rpc("tools/call", {"name": "list_my_venues", "arguments": {}})
            await client.post("/mcp", headers=bearer("manager-token"), json=call)

            response = await client.post("/mcp", headers=bearer("customer-token"), json=call)

            result = response.json()["result"]
            assert result["isError"] is True
            assert "Access denied" in result["content"][0]["text"]
            assert ("customer-token", "GET", "/manager/venues/") not in mobile_api["calls"]


@one_event_loop
class TestStatelessTransport:
    """The server keeps no session, so any task can answer any request."""

    async def test_initialize_returns_json_without_a_session(self, hosted):
        """initialize answers with plain JSON and hands out no session id."""
        async with hosted() as client:
            response = await client.post(
                "/mcp",
                headers=bearer("manager-token"),
                json=rpc(
                    "initialize",
                    {
                        "protocolVersion": "2025-06-18",
                        "capabilities": {},
                        "clientInfo": {"name": "test", "version": "0"},
                    },
                ),
            )

            assert response.status_code == 200
            assert response.headers["content-type"].startswith("application/json")
            assert "mcp-session-id" not in response.headers

    async def test_tools_can_be_listed_without_initialize(self, hosted):
        """A request needs no earlier request on the same connection."""
        async with hosted() as client:
            response = await client.post(
                "/mcp", headers=bearer("manager-token"), json=rpc("tools/list")
            )

            assert response.status_code == 200
            names = [tool["name"] for tool in response.json()["result"]["tools"]]
            assert "list_my_venues" in names

    async def test_session_delete_is_refused_and_harmless(self, hosted):
        """A client that ends a session gets 405, and its next call still works."""
        async with hosted() as client:
            deleted = await client.delete("/mcp", headers=bearer("manager-token"))
            listed = await client.post(
                "/mcp", headers=bearer("manager-token"), json=rpc("tools/list")
            )

            assert deleted.status_code == 405
            assert listed.status_code == 200


class TestRunMode:
    """main() starts the transport the settings ask for."""

    def test_stdio_mode_runs_the_default_transport(self, monkeypatch):
        """Without configuration main() runs over stdio."""
        monkeypatch.setattr(settings, "transport", "stdio")

        with patch.object(main.mcp, "run") as run:
            main.main()

        run.assert_called_once_with()

    def test_hosted_mode_runs_stateless_http(self, monkeypatch):
        """In hosted mode main() serves stateless Streamable HTTP with JSON responses."""
        monkeypatch.setattr(settings, "transport", "http")

        with patch.object(main.mcp, "run") as run:
            main.main()

        kwargs = run.call_args.kwargs
        assert kwargs["transport"] == "http"
        assert kwargs["host"] == "0.0.0.0"
        assert kwargs["port"] == 8080
        assert kwargs["path"] == "/mcp"
        assert kwargs["stateless_http"] is True
        assert kwargs["json_response"] is True
        assert kwargs["uvicorn_config"]["timeout_graceful_shutdown"] == 10


@one_event_loop
class TestToolListByRole:
    """A caller is shown the tools of its own roles and no others."""

    @staticmethod
    async def tool_names(client, token):
        response = await client.post("/mcp", headers=bearer(token), json=rpc("tools/list"))
        assert response.status_code == 200
        return {tool["name"] for tool in response.json()["result"]["tools"]}

    async def test_manager_sees_manager_tools_only(self, hosted):
        """A manager is not shown admin, partner or customer tools."""
        async with hosted() as client:
            names = await self.tool_names(client, "manager-token")

            assert {"list_my_venues", "update_booking_status"} <= names
            assert "list_users" not in names
            assert "accept_quote_request" not in names
            assert "request_booking_cancellation" not in names

    async def test_admin_service_token_sees_admin_tools_only(self, hosted):
        """A token whose only role is admin is shown admin tools and nothing that writes."""
        async with hosted() as client:
            names = await self.tool_names(client, "admin-service-token")

            assert {"list_users", "get_platform_statistics", "list_bookings"} <= names
            assert "list_my_venues" not in names
            assert "update_booking_status" not in names
            assert "create_service" not in names
            assert "request_booking_cancellation" not in names

    async def test_partner_sees_partner_tools_only(self, hosted):
        """A partner is shown the quote and service tools."""
        async with hosted() as client:
            names = await self.tool_names(client, "partner-token")

            assert {"accept_quote_request", "list_services"} <= names
            assert "list_my_venues" not in names
            assert "list_users" not in names

    async def test_customer_sees_customer_tools_only(self, hosted):
        """A user without a special role is shown the customer tools."""
        async with hosted() as client:
            names = await self.tool_names(client, "customer-token")

            assert {"customer_search_venues", "list_my_bookings"} <= names
            assert "list_my_venues" not in names
            assert "list_users" not in names

    async def test_every_caller_sees_the_health_check(self, hosted):
        """The health check tool belongs to no role and is always listed."""
        async with hosted() as client:
            for token in PROFILES:
                assert "health_check" in await self.tool_names(client, token)

    async def test_hidden_tool_cannot_be_called(self, hosted, mobile_api):
        """A tool that is not listed for a caller is refused when called by name."""
        async with hosted() as client:
            response = await client.post(
                "/mcp",
                headers=bearer("manager-token"),
                json=rpc("tools/call", {"name": "list_users", "arguments": {}}),
            )

            assert response.json()["result"]["isError"] is True
            assert ("manager-token", "GET", "/admin/users/") not in mobile_api["calls"]


class TestToolTags:
    """Every tool states which role it is for."""

    def test_every_tool_has_exactly_one_audience(self):
        """A tool without an audience tag would be hidden from everyone on a hosted server."""
        audiences = {"admin", "manager", "partner", "customer", "public"}

        for name, tool in main.mcp._tool_manager._tools.items():
            assert len(tool.tags & audiences) == 1, f"{name} has tags {tool.tags}"


class TestStdioToolList:
    """The stdio transport keeps its behaviour."""

    async def test_stdio_server_lists_every_tool(self, monkeypatch):
        """A local stdio server serves one user and lists all tools, as before."""
        monkeypatch.setattr(settings, "transport", "stdio")
        tools = list(main.mcp._tool_manager._tools.values())

        async def call_next(context):
            return tools

        listed = await RoleToolFilter().on_list_tools(MagicMock(), call_next)

        assert listed == tools
