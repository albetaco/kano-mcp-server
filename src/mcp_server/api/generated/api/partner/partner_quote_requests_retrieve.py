from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.partner_quote_requests_retrieve_response_200 import (
    PartnerQuoteRequestsRetrieveResponse200,
)
from ...models.partner_quote_requests_retrieve_status import (
    PartnerQuoteRequestsRetrieveStatus,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
    status: PartnerQuoteRequestsRetrieveStatus | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["page"] = page

    params["page_size"] = page_size

    json_status: str | Unset = UNSET
    if not isinstance(status, Unset):
        json_status = status.value

    params["status"] = json_status

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/mobile/partner/quote-requests/",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> PartnerQuoteRequestsRetrieveResponse200 | None:
    if response.status_code == 200:
        response_200 = PartnerQuoteRequestsRetrieveResponse200.from_dict(
            response.json()
        )

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[PartnerQuoteRequestsRetrieveResponse200]:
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
    status: PartnerQuoteRequestsRetrieveStatus | Unset = UNSET,
) -> Response[PartnerQuoteRequestsRetrieveResponse200]:
    """List quote requests

     List quote requests for the authenticated partner with filtering and pagination support.

    Args:
        page (int | Unset):
        page_size (int | Unset):
        status (PartnerQuoteRequestsRetrieveStatus | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PartnerQuoteRequestsRetrieveResponse200]
    """

    kwargs = _get_kwargs(
        page=page,
        page_size=page_size,
        status=status,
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
    status: PartnerQuoteRequestsRetrieveStatus | Unset = UNSET,
) -> PartnerQuoteRequestsRetrieveResponse200 | None:
    """List quote requests

     List quote requests for the authenticated partner with filtering and pagination support.

    Args:
        page (int | Unset):
        page_size (int | Unset):
        status (PartnerQuoteRequestsRetrieveStatus | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PartnerQuoteRequestsRetrieveResponse200
    """

    return sync_detailed(
        client=client,
        page=page,
        page_size=page_size,
        status=status,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
    status: PartnerQuoteRequestsRetrieveStatus | Unset = UNSET,
) -> Response[PartnerQuoteRequestsRetrieveResponse200]:
    """List quote requests

     List quote requests for the authenticated partner with filtering and pagination support.

    Args:
        page (int | Unset):
        page_size (int | Unset):
        status (PartnerQuoteRequestsRetrieveStatus | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PartnerQuoteRequestsRetrieveResponse200]
    """

    kwargs = _get_kwargs(
        page=page,
        page_size=page_size,
        status=status,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    page: int | Unset = UNSET,
    page_size: int | Unset = UNSET,
    status: PartnerQuoteRequestsRetrieveStatus | Unset = UNSET,
) -> PartnerQuoteRequestsRetrieveResponse200 | None:
    """List quote requests

     List quote requests for the authenticated partner with filtering and pagination support.

    Args:
        page (int | Unset):
        page_size (int | Unset):
        status (PartnerQuoteRequestsRetrieveStatus | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PartnerQuoteRequestsRetrieveResponse200
    """

    return (
        await asyncio_detailed(
            client=client,
            page=page,
            page_size=page_size,
            status=status,
        )
    ).parsed
