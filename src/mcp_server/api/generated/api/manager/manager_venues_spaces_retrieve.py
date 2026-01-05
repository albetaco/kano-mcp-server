from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.manager_venues_spaces_retrieve_response_200 import (
    ManagerVenuesSpacesRetrieveResponse200,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    venue_slug: str,
    *,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["page"] = page

    params["page_size"] = page_size

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/mobile/manager/venues/{venue_slug}/spaces/".format(
            venue_slug=quote(str(venue_slug), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ManagerVenuesSpacesRetrieveResponse200 | None:
    if response.status_code == 200:
        response_200 = ManagerVenuesSpacesRetrieveResponse200.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[ManagerVenuesSpacesRetrieveResponse200]:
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
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
) -> Response[ManagerVenuesSpacesRetrieveResponse200]:
    """List spaces

     List spaces for a venue.

    Args:
        venue_slug (str):
        page (int | Unset):
        page_size (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ManagerVenuesSpacesRetrieveResponse200]
    """

    kwargs = _get_kwargs(
        venue_slug=venue_slug,
        page=page,
        page_size=page_size,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    venue_slug: str,
    *,
    client: AuthenticatedClient,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
) -> ManagerVenuesSpacesRetrieveResponse200 | None:
    """List spaces

     List spaces for a venue.

    Args:
        venue_slug (str):
        page (int | Unset):
        page_size (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ManagerVenuesSpacesRetrieveResponse200
    """

    return sync_detailed(
        venue_slug=venue_slug,
        client=client,
        page=page,
        page_size=page_size,
    ).parsed


async def asyncio_detailed(
    venue_slug: str,
    *,
    client: AuthenticatedClient,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
) -> Response[ManagerVenuesSpacesRetrieveResponse200]:
    """List spaces

     List spaces for a venue.

    Args:
        venue_slug (str):
        page (int | Unset):
        page_size (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ManagerVenuesSpacesRetrieveResponse200]
    """

    kwargs = _get_kwargs(
        venue_slug=venue_slug,
        page=page,
        page_size=page_size,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    venue_slug: str,
    *,
    client: AuthenticatedClient,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
) -> ManagerVenuesSpacesRetrieveResponse200 | None:
    """List spaces

     List spaces for a venue.

    Args:
        venue_slug (str):
        page (int | Unset):
        page_size (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ManagerVenuesSpacesRetrieveResponse200
    """

    return (
        await asyncio_detailed(
            venue_slug=venue_slug,
            client=client,
            page=page,
            page_size=page_size,
        )
    ).parsed
