"""Customer tools for the user's own bookings."""

import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, InvalidRequestError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.tools.customer.rendering import (
    render_booking,
    render_bookings,
    render_cancellation_prompt,
    render_cancellation_request,
)
from mcp_server.utils.audit import audit_log
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)


def _booking_not_found(booking_id: str) -> str:
    return f"Booking '{booking_id}' not found. It may belong to another account."


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def list_my_bookings(
    ctx: Context,
    when: Optional[str] = None,
    status: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    venue_slug: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List the signed-in user's own bookings.

    Use when the user asks about their bookings ("my bookings", "what do I
    have coming up", "my past parties"). Lists the bookings the user made
    and the bookings of parties someone shared with them. Each line has
    the date and time, venue and space, state, guests, price and the id
    that customer_get_booking_details takes. A shared booking shows no
    price: payment stays with the person who booked.

    The state is shown as a label in the user's language with a stable code
    in brackets. A checkout that was never finished is not listed.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        when: "upcoming" (soonest first) or "past" (latest first). Without
            it, all bookings, latest first
        status: One state code: pending_approval, approved_awaiting_payment,
            confirmed, rejected, requested_cancellation, cancelled,
            proposals_sent or capture_failed
        start_date: First date, YYYY-MM-DD or a phrase such as "today"
        end_date: Last date, in the same forms
        venue_slug: Venue slug, to list bookings at one venue
        page: Page number, starting at 1
        page_size: Bookings per page (20 by default, 100 at most)

    Returns:
        The bookings and the total count

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        params: Dict[str, Any] = {}
        if when:
            params["when"] = when
        if status:
            params["status"] = status
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)
        if venue_slug:
            params["venue"] = venue_slug
        if page is not None:
            params["page"] = page
        if page_size is not None:
            params["page_size"] = page_size
    except ValueError as e:
        # A date the tool could not read. The message says which forms work.
        return str(e)

    try:
        response = await api_client.get("/bookings/my/", params=params)
        if not response.data.get("bookings"):
            return "No bookings found."
        return render_bookings(response.data)
    except APIError as e:
        return handle_api_error(e, "booking listing", logger)
    except Exception as e:
        logger.error(f"Unexpected error in list_my_bookings: {e}")
        return f"An error occurred while listing bookings: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_booking_details(
    ctx: Context,
    booking_id: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Show one of the signed-in user's bookings.

    Use when the user asks about a specific booking: its state, venue and
    time, guests, price and deposit, chosen menus and services, the note to
    the venue, the changes and cancellations policy that was accepted, and
    whether a cancellation can still be asked for. Take the id from
    list_my_bookings. Only the user's own bookings can be read.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        booking_id: Booking id (UUID from list_my_bookings)

    Returns:
        The booking in full, with the link to its page on the site

    Raises:
        PermissionError: If user is not authenticated
        NotFoundError: If the booking does not exist or is not the user's
    """
    try:
        response = await api_client.get(f"/bookings/{booking_id}/")
        return render_booking(response.data)
    except NotFoundError:
        return _booking_not_found(booking_id)
    except APIError as e:
        return handle_api_error(e, "booking details", logger, _booking_not_found(booking_id))
    except Exception as e:
        logger.error(f"Unexpected error in get_booking_details: {e}")
        return f"An error occurred while fetching booking details: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def request_booking_cancellation(
    ctx: Context,
    booking_id: str,
    reason: str,
    confirm: bool = False,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Ask for one of the user's bookings to be cancelled. This is a request.

    Use when the user wants to cancel a booking. The call records the
    request with its reason and tells KanoParty staff. It does not cancel
    the booking and returns no money: the venue or KanoParty staff confirm
    the request afterwards. Tell the user exactly that. Do not tell them
    the booking is cancelled or that a refund is on its way.

    The first call, without confirm, sends nothing and says what will be
    sent. Call again with confirm=True after the user agreed. The request
    is refused when the booking is already cancelled or rejected, when a
    cancellation was already asked for, or when the booking is less than
    two days away. customer_get_booking_details says whether a
    cancellation can still be asked for.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        booking_id: Booking id (UUID from list_my_bookings)
        reason: Why the user wants to cancel, in their words. Required, at
            most 2000 characters
        confirm: True to send the request. False (default) only describes it

    Returns:
        Confirmation that the request was sent, or why it was not

    Raises:
        PermissionError: If user is not authenticated
        NotFoundError: If the booking does not exist or is not the user's
    """
    reason = (reason or "").strip()
    if not reason:
        return "A reason is required. Ask the user why they want to cancel, then call again."
    if not confirm:
        return render_cancellation_prompt(booking_id, reason)

    def audit(outcome: str) -> None:
        # The reason is the customer's own words and stays out of the log.
        audit_log(
            action="booking.cancel_request",
            resource_type="booking",
            resource_id=booking_id,
            outcome=outcome,
            user_profile=user_profile,
        )

    try:
        response = await api_client.post(
            f"/bookings/{booking_id}/cancel-request/", data={"reason": reason}
        )
        audit("success")
        return render_cancellation_request(booking_id, response.data)
    except NotFoundError:
        audit("failure")
        return _booking_not_found(booking_id)
    except InvalidRequestError as e:
        # The API says why: already asked for, too close to the date, and so on.
        audit("failure")
        return f"The cancellation request was not sent. {e}"
    except APIError as e:
        audit("failure")
        return handle_api_error(e, "cancellation request", logger, _booking_not_found(booking_id))
    except Exception as e:
        logger.error(f"Unexpected error in request_booking_cancellation: {e}")
        return f"An error occurred while sending the cancellation request: {str(e)}"
