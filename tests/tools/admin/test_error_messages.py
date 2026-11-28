"""What the model is told when the Mobile API refuses an admin call.

These tests go through the real API client with a fake HTTP transport, so the
client's own error handling runs. The bodies are the ones the Mobile API
sends.
"""

from unittest.mock import patch

import httpx
import pytest

from mcp_server.api import client as client_module
from mcp_server.tools.admin.bookings import get_booking_details, list_bookings
from mcp_server.tools.admin.users import list_users

ADMIN_PROFILE = {
    "data": {
        "user": {"id": "service-token:1", "email": ""},
        "roles": {"is_admin": True, "is_manager": False, "is_partner": False},
    },
    "meta": {},
    "errors": [],
}


def envelope_error(message):
    return {"data": {}, "meta": {}, "errors": [{"message": message}]}


@pytest.fixture
def mobile_api():
    """Answer the profile check, and let a test set the answer for admin paths."""
    answers = {}

    def handler(request):
        if request.url.path.endswith("/auth/user-profile/"):
            return httpx.Response(200, json=ADMIN_PROFILE)
        for path_end, (status_code, body) in answers.items():
            if request.url.path.endswith(path_end):
                return httpx.Response(status_code, json=body)
        return httpx.Response(500, json=envelope_error("no answer set in the test"))

    real_async_client = httpx.AsyncClient

    def client_with_fake_transport(**kwargs):
        return real_async_client(transport=httpx.MockTransport(handler), **kwargs)

    with patch.object(client_module.httpx, "AsyncClient", client_with_fake_transport):
        yield answers


class TestRefusalsReachTheModel:
    async def test_missing_pii_scope_is_named(self, mock_context, mobile_api):
        """A 403 for a filter that needs admin:pii says so, so the model can explain it."""
        mobile_api["/admin/users/"] = (
            403,
            envelope_error("Filtering by search needs the admin:pii scope."),
        )

        result = await list_users(ctx=mock_context, search="maria")

        assert "admin:pii" in result

    async def test_invalid_status_lists_the_valid_ones(self, mock_context, mobile_api):
        """A 400 passes on the API's message, which names the values that work."""
        mobile_api["/admin/bookings/"] = (
            400,
            envelope_error("Invalid status. Use one of: cancelled, confirmed, rejected."),
        )

        result = await list_bookings(ctx=mock_context, status="pending")

        assert "Invalid status" in result
        assert "cancelled, confirmed, rejected" in result
        assert "{" not in result

    async def test_refusal_without_a_message_gets_a_plain_answer(self, mock_context, mobile_api):
        """A 403 in Django REST framework's own shape still reads as a permission problem."""
        mobile_api["/admin/users/"] = (403, {"detail": "You do not have permission."})

        result = await list_users(ctx=mock_context)

        assert "permission" in result.lower()

    async def test_missing_record_is_reported_as_not_found(self, mock_context, mobile_api):
        """A 404 for a record names the record, not a missing endpoint."""
        mobile_api["/admin/bookings/abc/"] = (404, envelope_error("Booking not found."))

        result = await get_booking_details(ctx=mock_context, booking_id="abc")

        assert result == "Booking with ID 'abc' not found."
