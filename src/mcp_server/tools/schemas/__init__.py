"""
Pydantic input schemas for MCP tools.

Each schema validates user-facing tool arguments before the tool runs.
Used with @validate_tool_input(SomeSchema) so invalid args are rejected
with clear, LLM-friendly messages. Injected params (ctx, api_client,
user_profile) are never part of these schemas.
"""

from mcp_server.tools.schemas.manager_bookings import (
    CreateQuickBookingInput,
    GetBookingDetailsInput,
    SearchBookingsInput,
    UpdateBookingStatusInput,
)

__all__ = [
    "CreateQuickBookingInput",
    "GetBookingDetailsInput",
    "SearchBookingsInput",
    "UpdateBookingStatusInput",
]
