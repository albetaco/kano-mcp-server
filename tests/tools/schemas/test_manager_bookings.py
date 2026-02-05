"""Tests for manager booking Pydantic input schemas."""

import pytest

from mcp_server.tools.schemas import (
    CreateQuickBookingInput,
    GetBookingDetailsInput,
    SearchBookingsInput,
    UpdateBookingStatusInput,
)


class TestGetBookingDetailsInput:
    """Tests for GetBookingDetailsInput."""

    def test_valid_uuid(self):
        """Valid UUID is accepted."""
        m = GetBookingDetailsInput.model_validate(
            {"booking_id": "550e8400-e29b-41d4-a716-446655440000"}
        )
        assert m.booking_id == "550e8400-e29b-41d4-a716-446655440000"

    def test_invalid_uuid_raises(self):
        """Invalid UUID raises with clear message."""
        with pytest.raises(ValueError) as exc_info:
            GetBookingDetailsInput.model_validate({"booking_id": "not-a-uuid"})
        assert "booking_id" in str(exc_info.value) or "UUID" in str(exc_info.value)


class TestUpdateBookingStatusInput:
    """Tests for UpdateBookingStatusInput."""

    def test_valid_input(self):
        """Valid booking_id and status accepted; status normalized."""
        m = UpdateBookingStatusInput.model_validate(
            {
                "booking_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "Confirmed",
            }
        )
        assert m.booking_id == "550e8400-e29b-41d4-a716-446655440000"
        assert m.status == "confirmed"
        assert m.reason is None

    def test_invalid_status_raises(self):
        """Invalid status raises."""
        with pytest.raises(ValueError):
            UpdateBookingStatusInput.model_validate(
                {
                    "booking_id": "550e8400-e29b-41d4-a716-446655440000",
                    "status": "invalid_status",
                }
            )


class TestSearchBookingsInput:
    """Tests for SearchBookingsInput."""

    def test_valid_query(self):
        """Query with min length accepted."""
        m = SearchBookingsInput.model_validate({"query": "john"})
        assert m.query == "john"
        assert m.venue_slug is None

    def test_query_too_short_raises(self):
        """Query shorter than 2 chars raises."""
        with pytest.raises(ValueError):
            SearchBookingsInput.model_validate({"query": "x"})


class TestCreateQuickBookingInput:
    """Tests for CreateQuickBookingInput."""

    def test_valid_minimal_input(self):
        """Valid required fields only."""
        m = CreateQuickBookingInput.model_validate(
            {
                "venue_slug": "my-venue",
                "space_id": "550e8400-e29b-41d4-a716-446655440000",
                "customer_name": "Jane Doe",
                "customer_phone": "+306912345678",
                "start_time": "2025-06-01T14:00",
                "end_time": "2025-06-01T18:00",
            }
        )
        assert m.venue_slug == "my-venue"
        assert m.customer_name == "Jane Doe"
        assert m.customer_email is None
        assert m.notes is None

    def test_invalid_slug_raises(self):
        """Invalid venue_slug raises."""
        with pytest.raises(ValueError):
            CreateQuickBookingInput.model_validate(
                {
                    "venue_slug": "Invalid Slug!",
                    "space_id": "550e8400-e29b-41d4-a716-446655440000",
                    "customer_name": "Jane Doe",
                    "customer_phone": "+306912345678",
                    "start_time": "2025-06-01",
                    "end_time": "2025-06-01",
                }
            )
