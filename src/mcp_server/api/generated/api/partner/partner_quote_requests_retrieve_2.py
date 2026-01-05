from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.partner_quote_requests_retrieve_2_response_200 import (
    PartnerQuoteRequestsRetrieve2Response200,
)
from ...models.partner_quote_requests_retrieve_2_response_403 import (
    PartnerQuoteRequestsRetrieve2Response403,
)
from ...models.partner_quote_requests_retrieve_2_response_404 import (
    PartnerQuoteRequestsRetrieve2Response404,
)
from ...types import Response


def _get_kwargs(
    quote_request_id: UUID,
) -> dict[str, Any]:
    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/mobile/partner/quote-requests/{quote_request_id}/".format(
            quote_request_id=quote(str(quote_request_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PartnerQuoteRequestsRetrieve2Response200
    | PartnerQuoteRequestsRetrieve2Response403
    | PartnerQuoteRequestsRetrieve2Response404
    | None
):
    if response.status_code == 200:
        response_200 = PartnerQuoteRequestsRetrieve2Response200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 403:
        response_403 = PartnerQuoteRequestsRetrieve2Response403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PartnerQuoteRequestsRetrieve2Response404.from_dict(
            response.json()
        )

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    PartnerQuoteRequestsRetrieve2Response200
    | PartnerQuoteRequestsRetrieve2Response403
    | PartnerQuoteRequestsRetrieve2Response404
]:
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
) -> Response[
    PartnerQuoteRequestsRetrieve2Response200
    | PartnerQuoteRequestsRetrieve2Response403
    | PartnerQuoteRequestsRetrieve2Response404
]:
    """Get quote request details

     Get detailed information about a specific quote request including quotes.

    Args:
        quote_request_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PartnerQuoteRequestsRetrieve2Response200 | PartnerQuoteRequestsRetrieve2Response403 | PartnerQuoteRequestsRetrieve2Response404]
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
) -> (
    PartnerQuoteRequestsRetrieve2Response200
    | PartnerQuoteRequestsRetrieve2Response403
    | PartnerQuoteRequestsRetrieve2Response404
    | None
):
    """Get quote request details

     Get detailed information about a specific quote request including quotes.

    Args:
        quote_request_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PartnerQuoteRequestsRetrieve2Response200 | PartnerQuoteRequestsRetrieve2Response403 | PartnerQuoteRequestsRetrieve2Response404
    """

    return sync_detailed(
        quote_request_id=quote_request_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    quote_request_id: UUID,
    *,
    client: AuthenticatedClient,
) -> Response[
    PartnerQuoteRequestsRetrieve2Response200
    | PartnerQuoteRequestsRetrieve2Response403
    | PartnerQuoteRequestsRetrieve2Response404
]:
    """Get quote request details

     Get detailed information about a specific quote request including quotes.

    Args:
        quote_request_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PartnerQuoteRequestsRetrieve2Response200 | PartnerQuoteRequestsRetrieve2Response403 | PartnerQuoteRequestsRetrieve2Response404]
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
) -> (
    PartnerQuoteRequestsRetrieve2Response200
    | PartnerQuoteRequestsRetrieve2Response403
    | PartnerQuoteRequestsRetrieve2Response404
    | None
):
    """Get quote request details

     Get detailed information about a specific quote request including quotes.

    Args:
        quote_request_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PartnerQuoteRequestsRetrieve2Response200 | PartnerQuoteRequestsRetrieve2Response403 | PartnerQuoteRequestsRetrieve2Response404
    """

    return (
        await asyncio_detailed(
            quote_request_id=quote_request_id,
            client=client,
        )
    ).parsed
