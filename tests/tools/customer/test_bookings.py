"""Tests for the customer booking tools."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mcp_server.api.client import APIError, InvalidRequestError, NotFoundError
from mcp_server.tools.customer.bookings import (
    get_booking_details,
    list_my_bookings,
    request_booking_cancellation,
)
from tests.tools.customer.samples import (
    answers,
    booking_detail,
    booking_list,
    booking_row,
    cancellation_request,
)

BOOKING_ID = "0b0f7a52-0000-4000-8000-000000000001"


class TestListMyBookings:
    """list_my_bookings lists the user's own bookings."""

    @pytest.mark.asyncio
    async def test_reads_my_bookings(self, as_customer):
        as_customer.get = answers(booking_list())

        await list_my_bookings(ctx=MagicMock())

        as_customer.get.assert_called_once_with("/bookings/my/", params={})

    @pytest.mark.asyncio
    async def test_every_filter_reaches_the_api_under_its_own_name(self, as_customer):
        as_customer.get = answers(booking_list())

        await list_my_bookings(
            ctx=MagicMock(),
            when="upcoming",
            status="confirmed",
            start_date="2030-01-01",
            end_date="2030-01-31",
            venue_slug="party-palace",
            page=2,
            page_size=10,
        )

        as_customer.get.assert_called_once_with(
            "/bookings/my/",
            params={
                "when": "upcoming",
                "status": "confirmed",
                "start_date": "2030-01-01",
                "end_date": "2030-01-31",
                "venue": "party-palace",
                "page": 2,
                "page_size": 10,
            },
        )

    @pytest.mark.asyncio
    async def test_row_shows_the_booking(self, as_customer):
        as_customer.get = answers(booking_list())

        result = await list_my_bookings(ctx=MagicMock())

        assert "2030-01-05 17:00-20:00" in result
        assert "Party Palace, Main Hall" in result
        assert "5 children, 10 adults" in result
        assert "€200.00" in result
        assert BOOKING_ID in result
        assert "showing 1 of 1" in result

    @pytest.mark.asyncio
    async def test_state_shows_the_label_and_the_stable_code(self, as_customer):
        """The label comes in the user's language. The code stays readable for the model."""
        as_customer.get = answers(booking_list())

        result = await list_my_bookings(ctx=MagicMock())

        assert "Επιβεβαιωμένη (confirmed)" in result

    @pytest.mark.asyncio
    async def test_shared_booking_says_so_and_shows_no_price(self, as_customer):
        row = booking_row(is_shared_with_me=True, price=None)
        as_customer.get = answers(booking_list(bookings=[row]))

        result = await list_my_bookings(ctx=MagicMock())

        assert "shared with you" in result
        assert "€" not in result
        assert "None" not in result

    @pytest.mark.asyncio
    async def test_more_pages_are_announced(self, as_customer):
        as_customer.get = answers(booking_list(count=45, next="https://api/bookings/my/?page=2"))

        result = await list_my_bookings(ctx=MagicMock())

        assert "showing 1 of 45" in result
        assert "next page" in result

    @pytest.mark.asyncio
    async def test_no_bookings_says_so(self, as_customer):
        as_customer.get = answers(booking_list(bookings=[], count=0))

        result = await list_my_bookings(ctx=MagicMock(), when="past")

        assert "No bookings found" in result

    @pytest.mark.asyncio
    async def test_date_that_cannot_be_read_is_not_sent(self, as_customer):
        result = await list_my_bookings(ctx=MagicMock(), start_date="the day after the fair")

        as_customer.get.assert_not_called()
        assert "Could not read the date" in result

    @pytest.mark.asyncio
    async def test_refusal_of_the_api_reaches_the_model(self, as_customer):
        as_customer.get = AsyncMock(
            side_effect=InvalidRequestError("Invalid when. Use one of: past, upcoming.")
        )

        result = await list_my_bookings(ctx=MagicMock(), when="someday")

        assert "Use one of: past, upcoming." in result


class TestGetBookingDetails:
    """customer_get_booking_details shows one of the user's bookings."""

    @pytest.mark.asyncio
    async def test_reads_the_booking_by_id(self, as_customer):
        as_customer.get = answers(booking_detail())

        await get_booking_details(ctx=MagicMock(), booking_id=BOOKING_ID)

        as_customer.get.assert_called_once_with(f"/bookings/{BOOKING_ID}/")

    @pytest.mark.asyncio
    async def test_shows_the_booking_in_full(self, as_customer):
        as_customer.get = answers(booking_detail())

        result = await get_booking_details(ctx=MagicMock(), booking_id=BOOKING_ID)

        assert "Anna turns six" in result
        assert "Επιβεβαιωμένη (confirmed)" in result
        assert "Party Palace" in result and "Main Hall" in result
        assert "2030-01-05" in result and "17:00-20:00" in result
        assert "5 children, 10 adults" in result
        assert "€200.00" in result
        assert "€220.00" in result
        assert "€50" in result
        assert "Kids menu" in result
        assert "Clown" in result
        assert "Nut allergy" in result
        assert "Free until 7 days before the party." in result
        assert "One change of date until 3 days before." in result
        assert "No confetti." in result
        assert "The KanoParty fee is not returned." in result
        assert "2029-12-01" in result
        assert "https://www.kanoparty.gr/bookings/" in result
        assert "None" not in result

    @pytest.mark.asyncio
    async def test_says_whether_a_cancellation_can_be_asked_for(self, as_customer):
        as_customer.get = answers(booking_detail())
        open_booking = await get_booking_details(ctx=MagicMock(), booking_id=BOOKING_ID)
        as_customer.get = answers(booking_detail(can_request_cancellation=False))
        closed_booking = await get_booking_details(ctx=MagicMock(), booking_id=BOOKING_ID)

        assert "request_booking_cancellation" in open_booking
        assert "cannot be asked for" in closed_booking

    @pytest.mark.asyncio
    async def test_shared_booking_keeps_the_money_out(self, as_customer):
        """Payment stays with the one who booked. The API sends no price and no deposit."""
        as_customer.get = answers(
            booking_detail(
                is_shared_with_me=True, price=None, deposit=None, price_before_discount=None
            )
        )

        result = await get_booking_details(ctx=MagicMock(), booking_id=BOOKING_ID)

        assert "shared with you" in result
        assert "Price" not in result
        assert "Deposit" not in result
        assert "€200.00" not in result
        assert "None" not in result

    @pytest.mark.asyncio
    async def test_booking_that_was_asked_to_cancel_shows_when_and_why(self, as_customer):
        as_customer.get = answers(
            booking_detail(
                status={"code": "requested_cancellation", "label": "Requested cancellation"},
                cancellation_requested_at="2029-12-20T09:00:00+02:00",
                cancellation_reason="We moved away",
                can_request_cancellation=False,
            )
        )

        result = await get_booking_details(ctx=MagicMock(), booking_id=BOOKING_ID)

        assert "2029-12-20" in result
        assert "We moved away" in result

    @pytest.mark.asyncio
    async def test_booking_without_a_stored_policy_still_renders(self, as_customer):
        as_customer.get = answers(
            booking_detail(cancellation_policy=None, menus=[], services=[], customer_note="")
        )

        result = await get_booking_details(ctx=MagicMock(), booking_id=BOOKING_ID)

        assert "Anna turns six" in result
        assert "None" not in result

    @pytest.mark.asyncio
    async def test_dates_of_a_closed_booking_are_shown(self, as_customer):
        as_customer.get = answers(
            booking_detail(
                status={"code": "rejected", "label": "Rejected"},
                confirmed_at=None,
                rejected_at="2029-12-03T08:00:00+02:00",
                can_request_cancellation=False,
                is_private=False,
            )
        )

        result = await get_booking_details(ctx=MagicMock(), booking_id=BOOKING_ID)

        assert "**Rejected:** 2029-12-03" in result
        assert "Confirmed" not in result
        assert "Private" not in result

    @pytest.mark.asyncio
    async def test_booking_of_someone_else_is_not_found(self, as_customer):
        as_customer.get = AsyncMock(side_effect=NotFoundError("Resource not found: x"))

        result = await get_booking_details(ctx=MagicMock(), booking_id="someone-elses")

        assert "Booking 'someone-elses' not found" in result
        assert "Mobile API endpoints" not in result


class TestRequestBookingCancellation:
    """request_booking_cancellation asks for a booking to be cancelled. It cancels nothing."""

    @pytest.mark.asyncio
    async def test_nothing_is_sent_without_confirmation(self, as_customer):
        result = await request_booking_cancellation(
            ctx=MagicMock(), booking_id=BOOKING_ID, reason="We moved away"
        )

        as_customer.post.assert_not_called()
        assert "confirm=True" in result
        assert "request" in result.lower()
        assert "We moved away" in result

    @pytest.mark.asyncio
    async def test_reason_is_required(self, as_customer):
        result = await request_booking_cancellation(
            ctx=MagicMock(), booking_id=BOOKING_ID, reason="   ", confirm=True
        )

        as_customer.post.assert_not_called()
        assert "reason" in result.lower()

    @pytest.mark.asyncio
    async def test_confirmed_request_goes_to_the_cancel_request_endpoint(self, as_customer):
        as_customer.post = answers(cancellation_request())

        await request_booking_cancellation(
            ctx=MagicMock(), booking_id=BOOKING_ID, reason=" We moved away ", confirm=True
        )

        as_customer.post.assert_called_once_with(
            f"/bookings/{BOOKING_ID}/cancel-request/", data={"reason": "We moved away"}
        )

    @pytest.mark.asyncio
    async def test_answer_says_it_is_a_request_that_others_confirm(self, as_customer):
        as_customer.post = answers(cancellation_request())

        result = await request_booking_cancellation(
            ctx=MagicMock(), booking_id=BOOKING_ID, reason="We moved away", confirm=True
        )

        assert "request" in result.lower()
        assert "venue or KanoParty staff" in result
        assert "Nothing is refunded" in result
        assert "Requested cancellation (requested_cancellation)" in result

    @pytest.mark.asyncio
    async def test_answer_never_claims_a_cancellation_a_refund_or_an_email(self, as_customer):
        """The old tool told the user their booking was cancelled, refunded and confirmed by email."""
        as_customer.post = answers(cancellation_request())

        confirmed = await request_booking_cancellation(
            ctx=MagicMock(), booking_id=BOOKING_ID, reason="We moved away", confirm=True
        )
        prompt = await request_booking_cancellation(
            ctx=MagicMock(), booking_id=BOOKING_ID, reason="We moved away"
        )

        for text in (confirmed.lower(), prompt.lower()):
            assert "cancelled" not in text
            assert "refund issued" not in text
            assert "email" not in text
            assert "✅ booking cancelled" not in text

    @pytest.mark.asyncio
    async def test_request_is_written_to_the_audit_log_without_the_reason(self, as_customer):
        """The reason is the customer's own words. The audit log holds no personal text."""
        as_customer.post = answers(cancellation_request())

        with patch("mcp_server.tools.customer.bookings.audit_log") as audit_log:
            await request_booking_cancellation(
                ctx=MagicMock(), booking_id=BOOKING_ID, reason="We moved away", confirm=True
            )

        audit_log.assert_called_once()
        logged = audit_log.call_args.kwargs
        assert logged["action"] == "booking.cancel_request"
        assert logged["resource_id"] == BOOKING_ID
        assert logged["outcome"] == "success"
        assert "We moved away" not in str(audit_log.call_args)

    @pytest.mark.asyncio
    async def test_refusal_of_the_api_is_the_answer(self, as_customer):
        as_customer.post = AsyncMock(
            side_effect=InvalidRequestError("A cancellation was already asked for this booking.")
        )

        with patch("mcp_server.tools.customer.bookings.audit_log") as audit_log:
            result = await request_booking_cancellation(
                ctx=MagicMock(), booking_id=BOOKING_ID, reason="Again", confirm=True
            )

        assert "A cancellation was already asked for this booking." in result
        assert "was sent" not in result
        assert audit_log.call_args.kwargs["outcome"] == "failure"

    @pytest.mark.asyncio
    async def test_failure_of_the_api_is_not_reported_as_sent(self, as_customer):
        """When the API fails, the user must not be told that the request went through."""
        as_customer.post = AsyncMock(side_effect=APIError("API request failed: 500"))

        with patch("mcp_server.tools.customer.bookings.audit_log") as audit_log:
            result = await request_booking_cancellation(
                ctx=MagicMock(), booking_id=BOOKING_ID, reason="We moved away", confirm=True
            )

        assert "was sent" not in result
        assert "error" in result.lower()
        assert audit_log.call_args.kwargs["outcome"] == "failure"

    @pytest.mark.asyncio
    async def test_booking_of_someone_else_is_not_found(self, as_customer):
        as_customer.post = AsyncMock(side_effect=NotFoundError("Resource not found: x"))

        result = await request_booking_cancellation(
            ctx=MagicMock(), booking_id="someone-elses", reason="Why not", confirm=True
        )

        assert "Booking 'someone-elses' not found" in result
        assert "was sent" not in result
