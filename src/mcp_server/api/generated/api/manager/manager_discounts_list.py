from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.paginated_api_response_list import PaginatedAPIResponseList
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    end_date: str | Unset = UNSET,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
    space_slug: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["end_date"] = end_date

    params["page"] = page

    params["page_size"] = page_size

    params["space_slug"] = space_slug

    params["start_date"] = start_date

    params["venue_slug"] = venue_slug

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/mobile/manager/discounts/",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> PaginatedAPIResponseList | None:
    if response.status_code == 200:
        response_200 = PaginatedAPIResponseList.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[PaginatedAPIResponseList]:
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
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
    space_slug: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> Response[PaginatedAPIResponseList]:
    """List discounts

     List discounts for venues the manager has access to, with filtering support.

    Args:
        end_date (str | Unset):
        page (int | Unset):
        page_size (int | Unset):
        space_slug (str | Unset):
        start_date (str | Unset):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PaginatedAPIResponseList]
    """

    kwargs = _get_kwargs(
        end_date=end_date,
        page=page,
        page_size=page_size,
        space_slug=space_slug,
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
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
    space_slug: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> PaginatedAPIResponseList | None:
    """List discounts

     List discounts for venues the manager has access to, with filtering support.

    Args:
        end_date (str | Unset):
        page (int | Unset):
        page_size (int | Unset):
        space_slug (str | Unset):
        start_date (str | Unset):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PaginatedAPIResponseList
    """

    return sync_detailed(
        client=client,
        end_date=end_date,
        page=page,
        page_size=page_size,
        space_slug=space_slug,
        start_date=start_date,
        venue_slug=venue_slug,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    end_date: str | Unset = UNSET,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
    space_slug: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> Response[PaginatedAPIResponseList]:
    """List discounts

     List discounts for venues the manager has access to, with filtering support.

    Args:
        end_date (str | Unset):
        page (int | Unset):
        page_size (int | Unset):
        space_slug (str | Unset):
        start_date (str | Unset):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PaginatedAPIResponseList]
    """

    kwargs = _get_kwargs(
        end_date=end_date,
        page=page,
        page_size=page_size,
        space_slug=space_slug,
        start_date=start_date,
        venue_slug=venue_slug,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    end_date: str | Unset = UNSET,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
    space_slug: str | Unset = UNSET,
    start_date: str | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> PaginatedAPIResponseList | None:
    """List discounts

     List discounts for venues the manager has access to, with filtering support.

    Args:
        end_date (str | Unset):
        page (int | Unset):
        page_size (int | Unset):
        space_slug (str | Unset):
        start_date (str | Unset):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PaginatedAPIResponseList
    """

    return (
        await asyncio_detailed(
            client=client,
            end_date=end_date,
            page=page,
            page_size=page_size,
            space_slug=space_slug,
            start_date=start_date,
            venue_slug=venue_slug,
        )
    ).parsed
