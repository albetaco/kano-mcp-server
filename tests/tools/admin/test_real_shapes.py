"""Admin tools against the response shapes of the Mobile API admin endpoints."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.tools.admin.analytics import check_system_health
from mcp_server.tools.admin.bookings import (
    get_booking_details,
    get_booking_statistics,
    list_bookings,
)
from mcp_server.tools.admin.quotes import (
    get_quote_request_details,
    get_quote_request_statistics,
    list_quote_requests,
)
from mcp_server.tools.admin.users import (
    get_user_by_email,
    get_user_details,
    get_user_statistics,
    list_users,
)
from mcp_server.tools.admin.venues import (
    get_venue_details,
    get_venue_statistics,
    list_venues,
    search_venues,
)

USER = {
    "id": "0b6f1c7e-0000-4000-8000-000000000001",
    "email": "maria@example.com",
    "first_name": "Maria",
    "last_name": "Papadopoulou",
    "roles": {"is_manager": True, "is_partner": False, "is_admin": False},
    "is_active": True,
    "date_joined": "2026-11-28T10:00:00Z",
}
USER_DETAIL = {
    **USER,
    "phone": "+306912345678",
    "last_login": "2026-11-28T11:00:00Z",
    "manager_venues": ["party-palace"],
    "partner_slug": None,
    "bookings_count": 3,
    "quote_requests_count": 1,
}
VENUE = {
    "id": "0b6f1c7e-0000-4000-8000-000000000002",
    "slug": "party-palace",
    "name": "Party Palace",
    "address": "1 Athens Road, Athens",
    "is_active": True,
    "is_registered": True,
    "created_at": "2026-01-10T10:00:00Z",
}
VENUE_DETAIL = {
    **VENUE,
    "phone": "+302101234567",
    "website": "https://partypalace.example",
    "spaces": [{"name": "Main Hall", "slug": "main-hall"}],
    "bookings_count": 42,
}
BOOKING = {
    "id": "0b6f1c7e-0000-4000-8000-000000000003",
    "title": "Birthday",
    "date": "2026-12-05",
    "start_time": "14:00:00",
    "end_time": "18:00:00",
    "status": "PREBOOKED",
    "workflow_status": "REJECTED",
    "venue": {"id": "v", "name": "Party Palace", "slug": "party-palace"},
    "space": {"id": "s", "name": "Main Hall", "slug": "main-hall"},
    "customer": {"name": "***", "email": "***", "phone": "***"},
    "adults": 10,
    "kids": 5,
    "price": "200.00",
    "created_at": "2026-11-28T10:00:00Z",
}
BOOKING_DETAIL = {
    **BOOKING,
    "status": "CONFIRMED",
    "workflow_status": "CONFIRMED",
    "is_private": False,
    "commission": "20.00",
    "booking_fee": "2.50",
    "deposit": 50,
    "deposit_payment": {
        "authorized_at": "2026-11-28T10:05:00Z",
        "captured_at": "2026-11-28T10:06:00Z",
        "amount_charged": "50.00",
        "currency": "eur",
        "payment_intent_id": "***",
    },
    "customer_note": "***",
    "cancellation_reason": "",
    "confirmed_at": "2026-11-28T10:06:00Z",
    "approved_at": None,
    "rejected_at": None,
    "cancellation_requested_at": None,
    "cancelled_at": None,
    "updated_at": "2026-11-28T10:06:00Z",
}
QUOTE_REQUEST = {
    "id": "0b6f1c7e-0000-4000-8000-000000000004",
    "provider_type": "venue",
    "provider_name": "Party Palace",
    "venue_slug": "party-palace",
    "date": "2026-12-20",
    "adults": 10,
    "kids": 5,
    "child_age": "***",
    "message": "***",
    "provider_status": "ACCEPTED",
    "request_status": "IN_PROGRESS",
    "quotes_count": 1,
    "created_at": "2026-11-28T10:00:00Z",
    "response_date": "2026-11-28T12:00:00Z",
}
QUOTE_REQUEST_DETAIL = {
    **QUOTE_REQUEST,
    "is_private": False,
    "customer": {"name": "Maria Papadopoulou", "email": "maria@example.com", "phone": ""},
    "quotes": [
        {
            "id": "q1",
            "price": "250.00",
            "start_time": "2026-12-20T14:00:00Z",
            "end_time": "2026-12-20T18:00:00Z",
            "customer_status": "PENDING",
            "deposit_paid": False,
            "details": "Private room",
            "created_at": "2026-11-28T12:00:00Z",
        }
    ],
    "updated_at": "2026-11-28T12:00:00Z",
}


def page(key, items, count=None):
    return {key: items, "count": count or len(items), "next": None, "previous": None}


def answers(bypass_auth, data):
    bypass_auth.get = AsyncMock(return_value=MagicMock(data=data))


class TestUserTools:
    async def test_list_shows_id_and_roles_so_the_next_call_can_use_them(
        self, mock_context, bypass_auth
    ):
        """Each line carries the id that get_user_details takes."""
        answers(bypass_auth, page("users", [USER], count=46))

        result = await list_users(ctx=mock_context)

        assert USER["id"] in result
        assert "maria@example.com" in result
        assert "manager" in result
        assert "1 of 46" in result

    async def test_details_show_venues_and_activity(self, mock_context, bypass_auth):
        """The detail names the venues a user manages and counts their activity."""
        answers(bypass_auth, {"user": USER_DETAIL})

        result = await get_user_details(ctx=mock_context, user_id=USER["id"])

        bypass_auth.get.assert_called_with(f"/admin/users/{USER['id']}/")
        assert "party-palace" in result
        assert "+306912345678" in result
        assert "Bookings: 3" in result

    async def test_lookup_by_email_uses_the_email_filter(self, mock_context, bypass_auth):
        """The email goes in a query parameter, never in the path."""
        answers(bypass_auth, page("users", [USER]))

        result = await get_user_by_email(ctx=mock_context, email="maria@example.com")

        bypass_auth.get.assert_called_with("/admin/users/", params={"email": "maria@example.com"})
        assert USER["id"] in result

    async def test_lookup_by_email_reports_no_match(self, mock_context, bypass_auth):
        """An email with no account gives a plain answer."""
        answers(bypass_auth, page("users", []))

        result = await get_user_by_email(ctx=mock_context, email="nobody@example.com")

        assert result == "User with email 'nobody@example.com' not found."

    async def test_details_accept_an_email(self, mock_context, bypass_auth):
        """get_user_details with an email looks the user up by email."""
        answers(bypass_auth, page("users", [USER]))

        result = await get_user_details(ctx=mock_context, user_id="maria@example.com")

        assert USER["id"] in result
        assert "error" not in result.lower()

    async def test_statistics_are_read_from_data_statistics(self, mock_context, bypass_auth):
        """Each figure gets its own line."""
        answers(bypass_auth, {"statistics": {"total_users": 46, "managers": 12}})

        result = await get_user_statistics(ctx=mock_context)

        assert "**Total Users:** 46" in result
        assert "{" not in result


class TestVenueTools:
    async def test_list_shows_the_slug(self, mock_context, bypass_auth):
        """Each line carries the slug that get_venue_details takes."""
        answers(bypass_auth, page("venues", [VENUE], count=161))

        result = await list_venues(ctx=mock_context, location="Athens")

        bypass_auth.get.assert_called_with("/admin/venues/", params={"location": "Athens"})
        assert "party-palace" in result
        assert "1 of 161" in result

    async def test_details_show_spaces_and_bookings(self, mock_context, bypass_auth):
        """The detail lists spaces, the booking count and whether the venue is active."""
        answers(bypass_auth, {"venue": VENUE_DETAIL})

        result = await get_venue_details(ctx=mock_context, venue_slug="party-palace")

        assert "Main Hall" in result
        assert "Bookings: 42" in result
        assert "active" in result.lower()

    async def test_statistics_for_one_venue_and_for_all(self, mock_context, bypass_auth):
        """Both statistics paths return wrapped figures."""
        answers(bypass_auth, {"statistics": {"total_bookings": 4, "venue_slug": "party-palace"}})

        one = await get_venue_statistics(ctx=mock_context, venue_slug="party-palace")
        every = await get_venue_statistics(ctx=mock_context)

        assert "**Total Bookings:** 4" in one
        assert "**Total Bookings:** 4" in every

    async def test_search_does_not_search_for_the_word_venues(self, mock_context, bypass_auth):
        """ "venues in Athens" filters by location, not by the name "venues"."""
        answers(bypass_auth, page("venues", [VENUE]))

        await search_venues(ctx=mock_context, query="venues in Athens")

        params = bypass_auth.get.call_args[1]["params"]
        assert params.get("location") == "Athens"
        assert "search" not in params


class TestBookingTools:
    async def test_list_shows_date_venue_and_both_statuses(self, mock_context, bypass_auth):
        """A rejected booking is recognisable although its status reads PREBOOKED."""
        answers(bypass_auth, page("bookings", [BOOKING], count=25))

        result = await list_bookings(ctx=mock_context, status="rejected")

        assert "2026-12-05" in result
        assert "Party Palace" in result
        assert "REJECTED" in result
        assert BOOKING["id"] in result
        assert "1 of 25" in result

    async def test_details_show_money_and_the_deposit(self, mock_context, bypass_auth):
        """The detail shows price, commission and the state of the deposit payment."""
        answers(bypass_auth, {"booking": BOOKING_DETAIL})

        result = await get_booking_details(ctx=mock_context, booking_id=BOOKING["id"])

        assert "200.00" in result
        assert "Commission" in result
        assert "captured" in result.lower()

    async def test_statistics_are_read_from_data_statistics(self, mock_context, bypass_auth):
        """Each figure gets its own line."""
        answers(bypass_auth, {"statistics": {"total_bookings": 5, "rejected_bookings": 1}})

        result = await get_booking_statistics(ctx=mock_context)

        assert "**Rejected Bookings:** 1" in result

    async def test_phrase_that_is_not_a_date_is_refused_before_the_call(
        self, mock_context, bypass_auth
    ):
        """The API takes YYYY-MM-DD, so an unreadable date never reaches it."""
        answers(bypass_auth, page("bookings", []))

        result = await list_bookings(ctx=mock_context, start_date="the day after the party")

        bypass_auth.get.assert_not_called()
        assert "YYYY-MM-DD" in result


class TestQuoteRequestTools:
    async def test_list_shows_provider_and_both_statuses(self, mock_context, bypass_auth):
        """Each line says where the request went and how far it got."""
        answers(bypass_auth, page("quote_requests", [QUOTE_REQUEST], count=15))

        result = await list_quote_requests(ctx=mock_context)

        assert "Party Palace" in result
        assert "ACCEPTED" in result
        assert "IN_PROGRESS" in result
        assert QUOTE_REQUEST["id"] in result

    async def test_details_show_the_customer_and_the_quotes(self, mock_context, bypass_auth):
        """The detail adds who asked and what was offered."""
        answers(bypass_auth, {"quote_request": QUOTE_REQUEST_DETAIL})

        result = await get_quote_request_details(
            ctx=mock_context, quote_request_id=QUOTE_REQUEST["id"]
        )

        assert "maria@example.com" in result
        assert "250.00" in result
        assert "PENDING" in result

    async def test_statistics_are_read_from_data_statistics(self, mock_context, bypass_auth):
        """Each figure gets its own line."""
        answers(bypass_auth, {"statistics": {"total_quote_requests": 2, "answered": 1}})

        result = await get_quote_request_statistics(ctx=mock_context)

        assert "**Total Quote Requests:** 2" in result


class TestSystemHealth:
    @staticmethod
    def health_response(status_code, body):
        response = MagicMock(status_code=status_code)
        response.json.return_value = body
        return response

    async def test_healthy_api_is_reported_healthy(self, mock_context, bypass_auth):
        """A 200 with a status is passed on."""
        bypass_auth.base_url = "https://api.test/api/v1/mobile"
        bypass_auth.session = MagicMock()
        bypass_auth.session.get = AsyncMock(
            return_value=self.health_response(200, {"status": "healthy", "message": "ok"})
        )

        result = await check_system_health(ctx=mock_context)

        bypass_auth.session.get.assert_called_with("https://api.test/api/v1/mobile/health/")
        assert "healthy" in result

    async def test_failing_api_is_not_reported_healthy(self, mock_context, bypass_auth):
        """A 404 or a 500 from the health endpoint is a failed check."""
        bypass_auth.base_url = "https://api.test/api/v1/mobile"
        bypass_auth.session = MagicMock()
        bypass_auth.session.get = AsyncMock(return_value=self.health_response(404, {}))

        result = await check_system_health(ctx=mock_context)

        assert "failed" in result.lower()
        assert "operational" not in result.lower()


class TestRemovedTools:
    def test_tools_without_a_data_source_are_gone(self):
        """No tool is registered for payments, API errors or reports."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        for name in ("get_payment_transactions", "get_api_errors", "generate_platform_report"):
            assert name not in tools
