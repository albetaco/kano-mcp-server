from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...models.manager_reject_quote_request_request import ManagerRejectQuoteRequestRequest
from ...models.quote_request_detail_response import QuoteRequestDetailResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    quote_request_id: UUID,
    *,
    body: (
        ManagerRejectQuoteRequestRequest
        | ManagerRejectQuoteRequestRequest
        | ManagerRejectQuoteRequestRequest
        | Unset
    ) = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/manager/quote-requests/{quote_request_id}/reject/".format(
            quote_request_id=quote(str(quote_request_id), safe=""),
        ),
    }

    if isinstance(body, ManagerRejectQuoteRequestRequest):
        if not isinstance(body, Unset):
            _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, ManagerRejectQuoteRequestRequest):
        if not isinstance(body, Unset):
            _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, ManagerRejectQuoteRequestRequest):
        if not isinstance(body, Unset):
            _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> APIResponse | QuoteRequestDetailResponse | None:
    if response.status_code == 200:
        response_200 = QuoteRequestDetailResponse.from_dict(response.json())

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
    body: (
        ManagerRejectQuoteRequestRequest
        | ManagerRejectQuoteRequestRequest
        | ManagerRejectQuoteRequestRequest
        | Unset
    ) = UNSET,
) -> Response[APIResponse | QuoteRequestDetailResponse]:
    """Reject quote request

     Reject a quote request. Quote request must be in PENDING status.

    Args:
        quote_request_id (UUID):
        body (ManagerRejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request
            (manager API).
        body (ManagerRejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request
            (manager API).
        body (ManagerRejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request
            (manager API).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse | QuoteRequestDetailResponse]
    """

    kwargs = _get_kwargs(
        quote_request_id=quote_request_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    quote_request_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        ManagerRejectQuoteRequestRequest
        | ManagerRejectQuoteRequestRequest
        | ManagerRejectQuoteRequestRequest
        | Unset
    ) = UNSET,
) -> APIResponse | QuoteRequestDetailResponse | None:
    """Reject quote request

     Reject a quote request. Quote request must be in PENDING status.

    Args:
        quote_request_id (UUID):
        body (ManagerRejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request
            (manager API).
        body (ManagerRejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request
            (manager API).
        body (ManagerRejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request
            (manager API).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse | QuoteRequestDetailResponse
    """

    return sync_detailed(
        quote_request_id=quote_request_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    quote_request_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        ManagerRejectQuoteRequestRequest
        | ManagerRejectQuoteRequestRequest
        | ManagerRejectQuoteRequestRequest
        | Unset
    ) = UNSET,
) -> Response[APIResponse | QuoteRequestDetailResponse]:
    """Reject quote request

     Reject a quote request. Quote request must be in PENDING status.

    Args:
        quote_request_id (UUID):
        body (ManagerRejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request
            (manager API).
        body (ManagerRejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request
            (manager API).
        body (ManagerRejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request
            (manager API).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse | QuoteRequestDetailResponse]
    """

    kwargs = _get_kwargs(
        quote_request_id=quote_request_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    quote_request_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        ManagerRejectQuoteRequestRequest
        | ManagerRejectQuoteRequestRequest
        | ManagerRejectQuoteRequestRequest
        | Unset
    ) = UNSET,
) -> APIResponse | QuoteRequestDetailResponse | None:
    """Reject quote request

     Reject a quote request. Quote request must be in PENDING status.

    Args:
        quote_request_id (UUID):
        body (ManagerRejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request
            (manager API).
        body (ManagerRejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request
            (manager API).
        body (ManagerRejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request
            (manager API).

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
            body=body,
        )
    ).parsed
