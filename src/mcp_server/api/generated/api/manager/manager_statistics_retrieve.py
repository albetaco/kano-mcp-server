from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...models.manager_statistics_response import ManagerStatisticsResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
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
        "url": "/api/v1/mobile/manager/statistics/",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> APIResponse | ManagerStatisticsResponse | None:
    if response.status_code == 200:
        response_200 = ManagerStatisticsResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = APIResponse.from_dict(response.json())

        return response_400

    if response.status_code == 403:
        response_403 = APIResponse.from_dict(response.json())

        return response_403

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[APIResponse | ManagerStatisticsResponse]:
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
) -> Response[APIResponse | ManagerStatisticsResponse]:
    """Get manager statistics

     Get aggregate statistics across all venues the manager has access to. Includes bookings, revenue,
    occupancy, quote requests, and conversion rates.

    Args:
        end_date (str | Unset):
        start_date (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse | ManagerStatisticsResponse]
    """

    kwargs = _get_kwargs(
        end_date=end_date,
        start_date=start_date,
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
) -> APIResponse | ManagerStatisticsResponse | None:
    """Get manager statistics

     Get aggregate statistics across all venues the manager has access to. Includes bookings, revenue,
    occupancy, quote requests, and conversion rates.

    Args:
        end_date (str | Unset):
        start_date (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse | ManagerStatisticsResponse
    """

    return sync_detailed(
        client=client,
        end_date=end_date,
        start_date=start_date,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    end_date: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
) -> Response[APIResponse | ManagerStatisticsResponse]:
    """Get manager statistics

     Get aggregate statistics across all venues the manager has access to. Includes bookings, revenue,
    occupancy, quote requests, and conversion rates.

    Args:
        end_date (str | Unset):
        start_date (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse | ManagerStatisticsResponse]
    """

    kwargs = _get_kwargs(
        end_date=end_date,
        start_date=start_date,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    end_date: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
) -> APIResponse | ManagerStatisticsResponse | None:
    """Get manager statistics

     Get aggregate statistics across all venues the manager has access to. Includes bookings, revenue,
    occupancy, quote requests, and conversion rates.

    Args:
        end_date (str | Unset):
        start_date (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse | ManagerStatisticsResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            end_date=end_date,
            start_date=start_date,
        )
    ).parsed
