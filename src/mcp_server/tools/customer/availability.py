"""Customer tools for checking when a venue is free."""

import asyncio
import logging
from typing import Any, Dict, List, Optional, Tuple

from fastmcp import Context

from mcp_server.api.client import APIError, InvalidRequestError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.tools.customer.rendering import render_availability, render_availability_of_many
from mcp_server.utils.error_handlers import format_error_message, handle_api_error
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)

MAX_VENUES = 10


def _availability_params(day: str, kids: Optional[int], adults: Optional[int]) -> Dict[str, Any]:
    """The query of an availability call. Zero is a party size and is sent."""
    params: Dict[str, Any] = {"date": day}
    if kids is not None:
        params["kids"] = kids
    if adults is not None:
        params["adults"] = adults
    return params


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def check_venue_availability(
    ctx: Context,
    venue_slug: str,
    date: str,
    kids: Optional[int] = None,
    adults: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Check which spaces and time slots of a venue are free on a date.

    Use when the user asks whether a venue is available ("Is Party Palace
    free on 12 December for 10 kids and 15 adults?"). For each space the
    answer says whether it takes parties that day and, for each of its time
    slots, whether the party fits. Time slots are fixed by the venue: there
    are no other start times or durations to ask for.

    The answer does not say how many other guests are booked. It checks
    availability only: a booking is made on the venue's page on the site,
    and the link is in the answer.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Venue slug (from customer_search_venues)
        date: The date, YYYY-MM-DD or a phrase such as "tomorrow". Not in
            the past
        kids: Children in the party, 0 to 500. Give it with adults for a
            real answer: without a party size, "fits" only means the slot
            still takes a party
        adults: Adults in the party, 0 to 500

    Returns:
        Each space with its time slots and whether the party fits

    Raises:
        PermissionError: If user is not authenticated
        NotFoundError: If the venue does not exist or is switched off
    """
    try:
        day = parse_date_param(date)
    except ValueError as e:
        # A date the tool could not read. The message says which forms work.
        return str(e)

    try:
        response = await api_client.get(
            f"/venues/{venue_slug}/availability/",
            params=_availability_params(day, kids, adults),
        )
        return render_availability(response.data)
    except NotFoundError:
        return f"Venue '{venue_slug}' not found."
    except APIError as e:
        return handle_api_error(e, "availability check", logger, f"Venue '{venue_slug}' not found.")
    except Exception as e:
        logger.error(f"Unexpected error in check_venue_availability: {e}")
        return f"An error occurred while checking availability: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def check_multiple_venues_availability(
    ctx: Context,
    venue_slugs: List[str],
    date: str,
    kids: Optional[int] = None,
    adults: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Compare up to 10 venues on one date.

    Use when the user wants to know which of several venues can take the
    party on a date. A venue counts as fitting only when one of its time
    slots fits the party, and the answer lists those slots. For the full
    picture of one venue use check_venue_availability.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slugs: Venue slugs (from customer_search_venues), 1 to 10
        date: The date, YYYY-MM-DD or a phrase such as "tomorrow". Not in
            the past
        kids: Children in the party, 0 to 500
        adults: Adults in the party, 0 to 500

    Returns:
        For each venue whether the party fits and in which time slots

    Raises:
        PermissionError: If user is not authenticated
    """
    slugs = list(dict.fromkeys(slug for slug in venue_slugs or [] if slug))
    if not slugs:
        return "Give at least one venue slug."
    if len(slugs) > MAX_VENUES:
        return f"Give at most {MAX_VENUES} venues in one call. {len(slugs)} were given."

    try:
        day = parse_date_param(date)
    except ValueError as e:
        # A date the tool could not read. The message says which forms work.
        return str(e)

    params = _availability_params(day, kids, adults)

    async def check(slug: str) -> Tuple[str, str, Any]:
        try:
            response = await api_client.get(f"/venues/{slug}/availability/", params=params)
            return slug, "ok", response.data
        except NotFoundError:
            return slug, "not_found", None
        except InvalidRequestError as e:
            return slug, "refused", e
        except APIError as e:
            logger.warning(f"Availability of {slug} could not be checked: {e}")
            return slug, "failed", str(e)

    try:
        results = await asyncio.gather(*(check(slug) for slug in slugs))
        # The API refuses the date or the party size, which are the same for
        # every venue. One line says so.
        for _, outcome, payload in results:
            if outcome == "refused":
                return format_error_message(payload)
        return render_availability_of_many(day, kids, adults, list(results))
    except Exception as e:
        logger.error(f"Unexpected error in check_multiple_venues_availability: {e}")
        return f"An error occurred while checking availability: {str(e)}"
