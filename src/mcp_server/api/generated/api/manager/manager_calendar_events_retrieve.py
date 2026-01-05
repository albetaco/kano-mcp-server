from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...models.manager_calendar_events_retrieve_event_type import (
    ManagerCalendarEventsRetrieveEventType,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    end: str,
    event_type: ManagerCalendarEventsRetrieveEventType | Unset = UNSET,
    space_slug: str | Unset = UNSET,
    start: str,
    venue_slug: str | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["end"] = end

    json_event_type: str | Unset = UNSET
    if not isinstance(event_type, Unset):
        json_event_type = event_type.value

    params["event_type"] = json_event_type

    params["space_slug"] = space_slug

    params["start"] = start

    params["venue_slug"] = venue_slug

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/mobile/manager/calendar/events/",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> APIResponse | None:
    if response.status_code == 200:
        response_200 = APIResponse.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[APIResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    end: str,
    event_type: ManagerCalendarEventsRetrieveEventType | Unset = UNSET,
    space_slug: str | Unset = UNSET,
    start: str,
    venue_slug: str | Unset = UNSET,
) -> Response[APIResponse]:
    """Get calendar events

     Get calendar events (bookings, discounts, closures) for the mobile app. Implements efficient date
    range queries, filtering, and caching.

    Args:
        end (str):
        event_type (ManagerCalendarEventsRetrieveEventType | Unset):
        space_slug (str | Unset):
        start (str):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        end=end,
        event_type=event_type,
        space_slug=space_slug,
        start=start,
        venue_slug=venue_slug,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    end: str,
    event_type: ManagerCalendarEventsRetrieveEventType | Unset = UNSET,
    space_slug: str | Unset = UNSET,
    start: str,
    venue_slug: str | Unset = UNSET,
) -> APIResponse | None:
    """Get calendar events

     Get calendar events (bookings, discounts, closures) for the mobile app. Implements efficient date
    range queries, filtering, and caching.

    Args:
        end (str):
        event_type (ManagerCalendarEventsRetrieveEventType | Unset):
        space_slug (str | Unset):
        start (str):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return sync_detailed(
        client=client,
        end=end,
        event_type=event_type,
        space_slug=space_slug,
        start=start,
        venue_slug=venue_slug,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    end: str,
    event_type: ManagerCalendarEventsRetrieveEventType | Unset = UNSET,
    space_slug: str | Unset = UNSET,
    start: str,
    venue_slug: str | Unset = UNSET,
) -> Response[APIResponse]:
    """Get calendar events

     Get calendar events (bookings, discounts, closures) for the mobile app. Implements efficient date
    range queries, filtering, and caching.

    Args:
        end (str):
        event_type (ManagerCalendarEventsRetrieveEventType | Unset):
        space_slug (str | Unset):
        start (str):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        end=end,
        event_type=event_type,
        space_slug=space_slug,
        start=start,
        venue_slug=venue_slug,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    end: str,
    event_type: ManagerCalendarEventsRetrieveEventType | Unset = UNSET,
    space_slug: str | Unset = UNSET,
    start: str,
    venue_slug: str | Unset = UNSET,
) -> APIResponse | None:
    """Get calendar events

     Get calendar events (bookings, discounts, closures) for the mobile app. Implements efficient date
    range queries, filtering, and caching.

    Args:
        end (str):
        event_type (ManagerCalendarEventsRetrieveEventType | Unset):
        space_slug (str | Unset):
        start (str):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            end=end,
            event_type=event_type,
            space_slug=space_slug,
            start=start,
            venue_slug=venue_slug,
        )
    ).parsed
