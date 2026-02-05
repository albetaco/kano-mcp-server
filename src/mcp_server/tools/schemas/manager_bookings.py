"""
Pydantic input schemas for manager booking tools.

Validators delegate to InputValidator so validation logic stays in one place.
"""

from typing import Optional

from pydantic import BaseModel, field_validator

from mcp_server.utils.validators import InputValidator


class GetBookingDetailsInput(BaseModel):
    """Input for get_booking_details: booking_id (UUID)."""

    booking_id: str

    @field_validator("booking_id")
    @classmethod
    def booking_id_uuid(cls, v: str) -> str:
        err = InputValidator.validate_uuid(v, "booking_id", required=True)
        if err:
            raise ValueError(err.message)
        return v


class UpdateBookingStatusInput(BaseModel):
    """Input for update_booking_status: booking_id, status, optional reason."""

    booking_id: str
    status: str
    reason: Optional[str] = None

    @field_validator("booking_id")
    @classmethod
    def booking_id_uuid(cls, v: str) -> str:
        err = InputValidator.validate_uuid(v, "booking_id", required=True)
        if err:
            raise ValueError(err.message)
        return v

    @field_validator("status")
    @classmethod
    def status_valid(cls, v: str) -> str:
        err, normalized = InputValidator.validate_status(
            v, "status", InputValidator.VALID_BOOKING_STATUSES, required=True
        )
        if err:
            raise ValueError(err.message)
        return normalized or v

    @field_validator("reason")
    @classmethod
    def reason_length(cls, v: Optional[str]) -> Optional[str]:
        if not v:
            return v
        err = InputValidator.validate_text_length(v, "reason", max_length=500)
        if err:
            raise ValueError(err.message)
        return v


class CreateQuickBookingInput(BaseModel):
    """Input for create_quick_booking: venue, space, customer, times, optional email/notes."""

    venue_slug: str
    space_id: str
    customer_name: str
    customer_phone: str
    start_time: str
    end_time: str
    customer_email: Optional[str] = None
    notes: Optional[str] = None

    @field_validator("venue_slug")
    @classmethod
    def venue_slug_valid(cls, v: str) -> str:
        err = InputValidator.validate_slug(v, "venue_slug", required=True)
        if err:
            raise ValueError(err.message)
        return v

    @field_validator("space_id")
    @classmethod
    def space_id_uuid(cls, v: str) -> str:
        err = InputValidator.validate_uuid(v, "space_id", required=True)
        if err:
            raise ValueError(err.message)
        return v

    @field_validator("customer_name")
    @classmethod
    def customer_name_valid(cls, v: str) -> str:
        err = InputValidator.validate_text_length(
            v, "customer_name", required=True, min_length=2, max_length=100
        )
        if err:
            raise ValueError(err.message)
        return v

    @field_validator("customer_phone")
    @classmethod
    def customer_phone_valid(cls, v: str) -> str:
        err = InputValidator.validate_phone(v, "customer_phone", required=True)
        if err:
            raise ValueError(err.message)
        return v

    @field_validator("start_time")
    @classmethod
    def start_time_date(cls, v: str) -> str:
        err, _ = InputValidator.validate_date(v, "start_time", required=True)
        if err:
            raise ValueError(err.message)
        return v

    @field_validator("end_time")
    @classmethod
    def end_time_date(cls, v: str) -> str:
        err, _ = InputValidator.validate_date(v, "end_time", required=True)
        if err:
            raise ValueError(err.message)
        return v

    @field_validator("customer_email")
    @classmethod
    def customer_email_valid(cls, v: Optional[str]) -> Optional[str]:
        if not v:
            return v
        err = InputValidator.validate_email(v, "customer_email")
        if err:
            raise ValueError(err.message)
        return v

    @field_validator("notes")
    @classmethod
    def notes_length(cls, v: Optional[str]) -> Optional[str]:
        if not v:
            return v
        err = InputValidator.validate_text_length(v, "notes", max_length=1000)
        if err:
            raise ValueError(err.message)
        return v


class SearchBookingsInput(BaseModel):
    """Input for search_bookings: query (min 2 chars), optional venue_slug."""

    query: str
    venue_slug: Optional[str] = None

    @field_validator("query")
    @classmethod
    def query_valid(cls, v: str) -> str:
        err = InputValidator.validate_text_length(
            v, "query", required=True, min_length=2, max_length=100
        )
        if err:
            raise ValueError(err.message)
        return v

    @field_validator("venue_slug")
    @classmethod
    def venue_slug_optional(cls, v: Optional[str]) -> Optional[str]:
        if not v:
            return v
        err = InputValidator.validate_slug(v, "venue_slug")
        if err:
            raise ValueError(err.message)
        return v
