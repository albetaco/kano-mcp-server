from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...models.manager_revenue_response import ManagerRevenueResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    end_date: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["end_date"] = end_date

    params["start_date"] = start_date

    params["venue_slug"] = venue_slug

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/mobile/manager/revenue/",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> APIResponse | ManagerRevenueResponse | None:
    if response.status_code == 200:
        response_200 = ManagerRevenueResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = APIResponse.from_dict(response.json())

        return response_400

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
) -> Response[APIResponse | ManagerRevenueResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    end_date: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> Response[APIResponse | ManagerRevenueResponse]:
    """Get manager revenue

     Get revenue data with optional filtering by venue and date range. Includes breakdowns by venue,
    period, and booking status.

    Args:
        end_date (str | Unset):
        start_date (str | Unset):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse | ManagerRevenueResponse]
    """

    kwargs = _get_kwargs(
        end_date=end_date,
        start_date=start_date,
        venue_slug=venue_slug,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    end_date: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> APIResponse | ManagerRevenueResponse | None:
    """Get manager revenue

     Get revenue data with optional filtering by venue and date range. Includes breakdowns by venue,
    period, and booking status.

    Args:
        end_date (str | Unset):
        start_date (str | Unset):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse | ManagerRevenueResponse
    """

    return sync_detailed(
        client=client,
        end_date=end_date,
        start_date=start_date,
        venue_slug=venue_slug,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    end_date: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> Response[APIResponse | ManagerRevenueResponse]:
    """Get manager revenue

     Get revenue data with optional filtering by venue and date range. Includes breakdowns by venue,
    period, and booking status.

    Args:
        end_date (str | Unset):
        start_date (str | Unset):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse | ManagerRevenueResponse]
    """

    kwargs = _get_kwargs(
        end_date=end_date,
        start_date=start_date,
        venue_slug=venue_slug,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    end_date: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> APIResponse | ManagerRevenueResponse | None:
    """Get manager revenue

     Get revenue data with optional filtering by venue and date range. Includes breakdowns by venue,
    period, and booking status.

    Args:
        end_date (str | Unset):
        start_date (str | Unset):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse | ManagerRevenueResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            end_date=end_date,
            start_date=start_date,
            venue_slug=venue_slug,
        )
    ).parsed
