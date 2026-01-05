from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...models.quote_request_detail_response import QuoteRequestDetailResponse
from ...types import Response


def _get_kwargs(
    quote_request_id: UUID,
) -> dict[str, Any]:
    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/mobile/manager/quote-requests/{quote_request_id}/".format(
            quote_request_id=quote(str(quote_request_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> APIResponse | QuoteRequestDetailResponse | None:
    if response.status_code == 200:
        response_200 = QuoteRequestDetailResponse.from_dict(response.json())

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
) -> Response[APIResponse | QuoteRequestDetailResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    quote_request_id: UUID,
    *,
    client: AuthenticatedClient,
) -> Response[APIResponse | QuoteRequestDetailResponse]:
    """Get quote request details

     Get detailed information about a specific quote request including quotes.

    Args:
        quote_request_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse | QuoteRequestDetailResponse]
    """

    kwargs = _get_kwargs(
        quote_request_id=quote_request_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    quote_request_id: UUID,
    *,
    client: AuthenticatedClient,
) -> APIResponse | QuoteRequestDetailResponse | None:
    """Get quote request details

     Get detailed information about a specific quote request including quotes.

    Args:
        quote_request_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse | QuoteRequestDetailResponse
    """

    return sync_detailed(
        quote_request_id=quote_request_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    quote_request_id: UUID,
    *,
    client: AuthenticatedClient,
) -> Response[APIResponse | QuoteRequestDetailResponse]:
    """Get quote request details

     Get detailed information about a specific quote request including quotes.

    Args:
        quote_request_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse | QuoteRequestDetailResponse]
    """

    kwargs = _get_kwargs(
        quote_request_id=quote_request_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    quote_request_id: UUID,
    *,
    client: AuthenticatedClient,
) -> APIResponse | QuoteRequestDetailResponse | None:
    """Get quote request details

     Get detailed information about a specific quote request including quotes.

    Args:
        quote_request_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse | QuoteRequestDetailResponse
    """

    return (
        await asyncio_detailed(
            quote_request_id=quote_request_id,
            client=client,
        )
    ).parsed
