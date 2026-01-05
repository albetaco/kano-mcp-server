from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    venue_slug: str,
    *,
    end_date: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["end_date"] = end_date

    params["start_date"] = start_date

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/mobile/manager/venues/{venue_slug}/statistics/".format(
            venue_slug=quote(str(venue_slug), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> APIResponse | None:
    if response.status_code == 200:
        response_200 = APIResponse.from_dict(response.json())

        return response_200

    if response.status_code == 403:
        response_403 = APIResponse.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = APIResponse.from_dict(response.json())

        return response_404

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
    venue_slug: str,
    *,
    client: AuthenticatedClient,
    end_date: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
) -> Response[APIResponse]:
    """Get venue statistics

     Get venue statistics including bookings, revenue, and views.

    Args:
        venue_slug (str):
        end_date (str | Unset):
        start_date (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        venue_slug=venue_slug,
        end_date=end_date,
        start_date=start_date,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    venue_slug: str,
    *,
    client: AuthenticatedClient,
    end_date: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
) -> APIResponse | None:
    """Get venue statistics

     Get venue statistics including bookings, revenue, and views.

    Args:
        venue_slug (str):
        end_date (str | Unset):
        start_date (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return sync_detailed(
        venue_slug=venue_slug,
        client=client,
        end_date=end_date,
        start_date=start_date,
    ).parsed


async def asyncio_detailed(
    venue_slug: str,
    *,
    client: AuthenticatedClient,
    end_date: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
) -> Response[APIResponse]:
    """Get venue statistics

     Get venue statistics including bookings, revenue, and views.

    Args:
        venue_slug (str):
        end_date (str | Unset):
        start_date (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        venue_slug=venue_slug,
        end_date=end_date,
        start_date=start_date,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    venue_slug: str,
    *,
    client: AuthenticatedClient,
    end_date: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
) -> APIResponse | None:
    """Get venue statistics

     Get venue statistics including bookings, revenue, and views.

    Args:
        venue_slug (str):
        end_date (str | Unset):
        start_date (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return (
        await asyncio_detailed(
            venue_slug=venue_slug,
            client=client,
            end_date=end_date,
            start_date=start_date,
        )
    ).parsed
