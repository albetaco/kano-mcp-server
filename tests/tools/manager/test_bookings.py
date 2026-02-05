"""Tests for manager booking tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.tools.manager.bookings import (
    create_quick_booking,
    format_booking_detailed,
    get_booking_details,
    list_bookings,
    search_bookings,
    update_booking_status,
)

# Valid UUIDs for testing
VALID_BOOKING_ID = "550e8400-e29b-41d4-a716-446655440000"
VALID_BOOKING_ID_2 = "550e8400-e29b-41d4-a716-446655440001"
VALID_SPACE_ID = "660e8400-e29b-41d4-a716-446655440000"
INVALID_UUID = "not-a-valid-uuid"


class TestListBookings:
    """Tests for list_bookings tool."""

    @pytest.mark.asyncio
    async def test_returns_booking_list(self, bypass_auth, sample_bookings):
        """Test list_bookings returns formatted booking list."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_bookings}))

        result = await list_bookings(ctx=MagicMock())

        # Check for booking IDs from fixture or status indicators
        assert "booking-1" in result or "Kids Party Zone" in result or "✅" in result
        bypass_auth.get.assert_called_once_with("/manager/bookings/", params={})

    @pytest.mark.asyncio
    async def test_with_filters(self, bypass_auth, sample_bookings):
        """Test list_bookings with various filters."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_bookings}))

        result = await list_bookings(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            start_date="2026-01-01",
            end_date="2026-01-31",
            status="confirmed",
        )

        bypass_auth.get.assert_called_once()
        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["venue_slug"] == "kids-party-zone"
        assert call_params["status"] == "confirmed"

    @pytest.mark.asyncio
    async def test_with_pagination(self, bypass_auth, sample_bookings):
        """Test list_bookings with pagination parameters."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_bookings}))

        await list_bookings(ctx=MagicMock(), page=2, page_size=10)

        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["page"] == 2
        assert call_params["page_size"] == 10

    @pytest.mark.asyncio
    async def test_no_bookings_found(self, bypass_auth):
        """Test list_bookings returns message when no bookings found."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await list_bookings(ctx=MagicMock())

        assert "No bookings found" in result

    @pytest.mark.asyncio
    async def test_handles_natural_language_dates(self, bypass_auth, sample_bookings):
        """Test list_bookings parses natural language dates."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_bookings}))

        await list_bookings(ctx=MagicMock(), start_date="today")

        bypass_auth.get.assert_called_once()
        # parse_date_param should convert "today" to ISO format
        call_params = bypass_auth.get.call_args[1]["params"]
        assert "start_date" in call_params

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test list_bookings handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await list_bookings(ctx=MagicMock())

        assert "error" in result.lower()

    @pytest.mark.asyncio
    async def test_invalid_status(self, bypass_auth):
        """Test list_bookings rejects invalid status."""
        result = await list_bookings(ctx=MagicMock(), status="invalid_status")

        assert "Error" in result
        assert "not a valid status" in result.lower()
        bypass_auth.get.assert_not_called()


class TestGetBookingDetails:
    """Tests for get_booking_details tool."""

    @pytest.mark.asyncio
    async def test_returns_booking_details(self, bypass_auth):
        """Test get_booking_details returns formatted booking details."""
        booking_data = {
            "id": VALID_BOOKING_ID,
            "customer": {"name": "John Doe", "email": "john@example.com"},
            "venue": {"name": "Kids Party Zone"},
            "space": {"name": "Main Hall"},
            "start_time": "2026-01-15T10:00:00Z",
            "end_time": "2026-01-15T12:00:00Z",
            "status": "confirmed",
            "total_price": "150.00",
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=booking_data))

        result = await get_booking_details(ctx=MagicMock(), booking_id=VALID_BOOKING_ID)

        assert VALID_BOOKING_ID in result
        assert "John Doe" in result
        assert "confirmed" in result
        bypass_auth.get.assert_called_once_with(f"/manager/bookings/{VALID_BOOKING_ID}/")

    @pytest.mark.asyncio
    async def test_booking_not_found(self, bypass_auth):
        """Test get_booking_details handles booking not found."""
        from mcp_server.api.client import NotFoundError

        bypass_auth.get = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await get_booking_details(ctx=MagicMock(), booking_id=VALID_BOOKING_ID)

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_invalid_booking_id(self, bypass_auth):
        """Test get_booking_details rejects invalid UUID (schema validation)."""
        result = await get_booking_details(ctx=MagicMock(), booking_id=INVALID_UUID)

        assert "booking_id" in result
        assert "UUID" in result or "uuid" in result.lower()
        bypass_auth.get.assert_not_called()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_booking_details handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await get_booking_details(ctx=MagicMock(), booking_id=VALID_BOOKING_ID)

        assert "error" in result.lower()


class TestUpdateBookingStatus:
    """Tests for update_booking_status tool."""

    @pytest.mark.asyncio
    async def test_updates_status_successfully(self, bypass_auth):
        """Test update_booking_status updates status successfully."""
        bypass_auth.patch = AsyncMock(
            return_value=MagicMock(data={"id": VALID_BOOKING_ID, "status": "confirmed"})
        )

        result = await update_booking_status(
            ctx=MagicMock(), booking_id=VALID_BOOKING_ID, status="confirmed"
        )

        assert "updated" in result.lower() or "confirmed" in result.lower()
        bypass_auth.patch.assert_called_once()
        call_data = bypass_auth.patch.call_args[1]["data"]
        assert call_data["status"] == "confirmed"

    @pytest.mark.asyncio
    async def test_with_reason(self, bypass_auth):
        """Test update_booking_status includes reason."""
        bypass_auth.patch = AsyncMock(
            return_value=MagicMock(data={"id": VALID_BOOKING_ID, "status": "cancelled"})
        )

        result = await update_booking_status(
            ctx=MagicMock(),
            booking_id=VALID_BOOKING_ID,
            status="cancelled",
            reason="Customer requested cancellation",
        )

        assert "cancelled" in result.lower() or "Customer requested" in result
        call_data = bypass_auth.patch.call_args[1]["data"]
        assert call_data["status_reason"] == "Customer requested cancellation"

    @pytest.mark.asyncio
    async def test_invalid_status(self, bypass_auth):
        """Test update_booking_status rejects invalid status (schema validation)."""
        result = await update_booking_status(
            ctx=MagicMock(), booking_id=VALID_BOOKING_ID, status="invalid_status"
        )

        assert "status" in result
        assert "valid" in result.lower()
        bypass_auth.patch.assert_not_called()

    @pytest.mark.asyncio
    async def test_valid_statuses(self, bypass_auth):
        """Test all valid statuses are accepted."""
        bypass_auth.patch = AsyncMock(
            return_value=MagicMock(data={"id": VALID_BOOKING_ID, "status": "completed"})
        )

        for status in ["confirmed", "cancelled", "rejected", "completed"]:
            await update_booking_status(ctx=MagicMock(), booking_id=VALID_BOOKING_ID, status=status)

        assert bypass_auth.patch.call_count == 4

    @pytest.mark.asyncio
    async def test_booking_not_found(self, bypass_auth):
        """Test update_booking_status handles booking not found."""
        from mcp_server.api.client import NotFoundError

        bypass_auth.patch = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await update_booking_status(
            ctx=MagicMock(), booking_id=VALID_BOOKING_ID, status="confirmed"
        )

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_invalid_booking_id(self, bypass_auth):
        """Test update_booking_status rejects invalid UUID (schema validation)."""
        result = await update_booking_status(
            ctx=MagicMock(), booking_id=INVALID_UUID, status="confirmed"
        )

        assert "booking_id" in result
        assert "UUID" in result or "uuid" in result.lower()
        bypass_auth.patch.assert_not_called()


class TestCreateQuickBooking:
    """Tests for create_quick_booking tool."""

    @pytest.mark.asyncio
    async def test_creates_booking_successfully(self, bypass_auth):
        """Test create_quick_booking creates booking successfully."""
        created_booking = {
            "id": VALID_BOOKING_ID_2,
            "customer": {"name": "Jane Doe", "phone": "+306912345678"},
            "venue": {"name": "Kids Party Zone"},
            "start_time": "2026-01-20T14:00:00Z",
            "end_time": "2026-01-20T16:00:00Z",
            "status": "confirmed",
        }
        bypass_auth.post = AsyncMock(return_value=MagicMock(data=created_booking))

        result = await create_quick_booking(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            space_id=VALID_SPACE_ID,
            customer_name="Jane Doe",
            customer_phone="+306912345678",
            start_time="2026-01-20",
            end_time="2026-01-21",
        )

        assert "created successfully" in result.lower()
        bypass_auth.post.assert_called_once()
        call_data = bypass_auth.post.call_args[1]["data"]
        assert call_data["customer_name"] == "Jane Doe"
        assert call_data["customer_phone"] == "+306912345678"

    @pytest.mark.asyncio
    async def test_with_optional_fields(self, bypass_auth):
        """Test create_quick_booking with optional fields."""
        bypass_auth.post = AsyncMock(return_value=MagicMock(data={"id": VALID_BOOKING_ID_2}))

        await create_quick_booking(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            space_id=VALID_SPACE_ID,
            customer_name="Jane Doe",
            customer_phone="+306912345678",
            start_time="2026-01-20",
            end_time="2026-01-21",
            customer_email="jane@example.com",
            notes="Birthday party for 10 kids",
        )

        call_data = bypass_auth.post.call_args[1]["data"]
        assert call_data["customer_email"] == "jane@example.com"
        assert call_data["notes"] == "Birthday party for 10 kids"

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test create_quick_booking handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.post = AsyncMock(side_effect=APIError("Slot not available", 400))

        result = await create_quick_booking(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            space_id=VALID_SPACE_ID,
            customer_name="Jane Doe",
            customer_phone="+306912345678",
            start_time="2026-01-20",
            end_time="2026-01-21",
        )

        assert "error" in result.lower()

    @pytest.mark.asyncio
    async def test_invalid_space_id(self, bypass_auth):
        """Test create_quick_booking rejects invalid space UUID (schema validation)."""
        result = await create_quick_booking(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            space_id="invalid-space-id",
            customer_name="Jane Doe",
            customer_phone="+306912345678",
            start_time="2026-01-20",
            end_time="2026-01-21",
        )

        assert "space_id" in result
        assert "UUID" in result or "uuid" in result.lower()
        bypass_auth.post.assert_not_called()

    @pytest.mark.asyncio
    async def test_invalid_phone(self, bypass_auth):
        """Test create_quick_booking rejects invalid phone (schema validation)."""
        result = await create_quick_booking(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            space_id=VALID_SPACE_ID,
            customer_name="Jane Doe",
            customer_phone="123",  # Too short
            start_time="2026-01-20",
            end_time="2026-01-21",
        )

        assert "customer_phone" in result or "phone" in result.lower()
        bypass_auth.post.assert_not_called()


class TestSearchBookings:
    """Tests for search_bookings tool."""

    @pytest.mark.asyncio
    async def test_searches_by_query(self, bypass_auth, sample_bookings):
        """Test search_bookings searches by customer name, email, or phone."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_bookings}))

        result = await search_bookings(ctx=MagicMock(), query="John Doe")

        assert "Found" in result
        bypass_auth.get.assert_called_once()
        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["search"] == "John Doe"

    @pytest.mark.asyncio
    async def test_with_venue_filter(self, bypass_auth, sample_bookings):
        """Test search_bookings with venue filter."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_bookings}))

        await search_bookings(
            ctx=MagicMock(), query="john@example.com", venue_slug="kids-party-zone"
        )

        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["search"] == "john@example.com"
        assert call_params["venue_slug"] == "kids-party-zone"

    @pytest.mark.asyncio
    async def test_no_results(self, bypass_auth):
        """Test search_bookings returns message when no results found."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await search_bookings(ctx=MagicMock(), query="nonexistent")

        assert "No bookings found" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test search_bookings handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await search_bookings(ctx=MagicMock(), query="test")

        assert "error" in result.lower()

    @pytest.mark.asyncio
    async def test_query_too_short(self, bypass_auth):
        """Test search_bookings rejects query that is too short (schema validation)."""
        result = await search_bookings(ctx=MagicMock(), query="a")

        assert "query" in result
        assert "at least" in result.lower() or "character" in result.lower()
        bypass_auth.get.assert_not_called()


class TestFormatBookingDetailed:
    """Tests for format_booking_detailed helper."""

    def test_basic_formatting(self):
        """Test basic booking formatting."""
        booking = {"id": VALID_BOOKING_ID, "status": "confirmed"}
        result = format_booking_detailed(booking)

        assert VALID_BOOKING_ID in result
        assert "confirmed" in result

    def test_with_customer_dict(self):
        """Test formatting with customer as dict."""
        booking = {
            "id": VALID_BOOKING_ID,
            "customer": {
                "name": "John Doe",
                "email": "john@example.com",
                "phone": "+30 123",
            },
        }
        result = format_booking_detailed(booking)

        assert "John Doe" in result
        assert "john@example.com" in result
        assert "+30 123" in result

    def test_with_customer_string(self):
        """Test formatting with customer as string."""
        booking = {"id": VALID_BOOKING_ID, "customer": "John Doe"}
        result = format_booking_detailed(booking)

        assert "John Doe" in result

    def test_with_venue_dict(self):
        """Test formatting with venue as dict."""
        booking = {"id": VALID_BOOKING_ID, "venue": {"name": "Kids Party Zone"}}
        result = format_booking_detailed(booking)

        assert "Kids Party Zone" in result

    def test_with_space_dict(self):
        """Test formatting with space as dict."""
        booking = {"id": VALID_BOOKING_ID, "space": {"name": "Main Hall"}}
        result = format_booking_detailed(booking)

        assert "Main Hall" in result

    def test_with_payment_info(self):
        """Test formatting with payment info."""
        booking = {
            "id": VALID_BOOKING_ID,
            "total_price": "150.00",
            "payment_status": "paid",
        }
        result = format_booking_detailed(booking)

        assert "150" in result
        assert "paid" in result

    def test_with_notes(self):
        """Test formatting with notes."""
        booking = {
            "id": VALID_BOOKING_ID,
            "notes": "Birthday party",
        }
        result = format_booking_detailed(booking)

        assert "Birthday party" in result

    def test_customer_full_name_fallback(self):
        """Test formatting uses full_name when name is not available."""
        booking = {
            "id": VALID_BOOKING_ID,
            "customer": {"full_name": "Jane Smith"},
        }
        result = format_booking_detailed(booking)

        assert "Jane Smith" in result
