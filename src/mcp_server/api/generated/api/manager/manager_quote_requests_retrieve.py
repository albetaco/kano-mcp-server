from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...models.manager_quote_requests_retrieve_status import (
    ManagerQuoteRequestsRetrieveStatus,
)
from ...models.quote_request_list_response import QuoteRequestListResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
    status: ManagerQuoteRequestsRetrieveStatus | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["page"] = page

    params["page_size"] = page_size

    json_status: str | Unset = UNSET
    if not isinstance(status, Unset):
        json_status = status.value

    params["status"] = json_status

    params["venue_slug"] = venue_slug

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/mobile/manager/quote-requests/",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> APIResponse | QuoteRequestListResponse | None:
    if response.status_code == 200:
        response_200 = QuoteRequestListResponse.from_dict(response.json())

        return response_200

    if response.status_code == 403:
        response_403 = APIResponse.from_dict(response.json())

        return response_403

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[APIResponse | QuoteRequestListResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
    status: ManagerQuoteRequestsRetrieveStatus | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> Response[APIResponse | QuoteRequestListResponse]:
    """List quote requests

     List quote requests for venues the manager has access to, with filtering and pagination support.

    Args:
        page (int | Unset):
        page_size (int | Unset):
        status (ManagerQuoteRequestsRetrieveStatus | Unset):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse | QuoteRequestListResponse]
    """

    kwargs = _get_kwargs(
        page=page,
        page_size=page_size,
        status=status,
        venue_slug=venue_slug,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
    status: ManagerQuoteRequestsRetrieveStatus | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> APIResponse | QuoteRequestListResponse | None:
    """List quote requests

     List quote requests for venues the manager has access to, with filtering and pagination support.

    Args:
        page (int | Unset):
        page_size (int | Unset):
        status (ManagerQuoteRequestsRetrieveStatus | Unset):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse | QuoteRequestListResponse
    """

    return sync_detailed(
        client=client,
        page=page,
        page_size=page_size,
        status=status,
        venue_slug=venue_slug,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
    status: ManagerQuoteRequestsRetrieveStatus | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> Response[APIResponse | QuoteRequestListResponse]:
    """List quote requests

     List quote requests for venues the manager has access to, with filtering and pagination support.

    Args:
        page (int | Unset):
        page_size (int | Unset):
        status (ManagerQuoteRequestsRetrieveStatus | Unset):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse | QuoteRequestListResponse]
    """

    kwargs = _get_kwargs(
        page=page,
        page_size=page_size,
        status=status,
        venue_slug=venue_slug,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
    status: ManagerQuoteRequestsRetrieveStatus | Unset = UNSET,
    venue_slug: str | Unset = UNSET,
) -> APIResponse | QuoteRequestListResponse | None:
    """List quote requests

     List quote requests for venues the manager has access to, with filtering and pagination support.

    Args:
        page (int | Unset):
        page_size (int | Unset):
        status (ManagerQuoteRequestsRetrieveStatus | Unset):
        venue_slug (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse | QuoteRequestListResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            page=page,
            page_size=page_size,
            status=status,
            venue_slug=venue_slug,
        )
    ).parsed
