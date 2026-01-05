from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.partner_quote_requests_reject_create_response_200 import (
    PartnerQuoteRequestsRejectCreateResponse200,
)
from ...models.partner_quote_requests_reject_create_response_400 import (
    PartnerQuoteRequestsRejectCreateResponse400,
)
from ...models.partner_quote_requests_reject_create_response_403 import (
    PartnerQuoteRequestsRejectCreateResponse403,
)
from ...models.partner_quote_requests_reject_create_response_404 import (
    PartnerQuoteRequestsRejectCreateResponse404,
)
from ...models.reject_quote_request_request import RejectQuoteRequestRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
    quote_request_id: UUID,
    *,
    body: RejectQuoteRequestRequest
    | RejectQuoteRequestRequest
    | RejectQuoteRequestRequest
    | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/partner/quote-requests/{quote_request_id}/reject/".format(
            quote_request_id=quote(str(quote_request_id), safe=""),
        ),
    }

    if isinstance(body, RejectQuoteRequestRequest):
        if not isinstance(body, Unset):
            _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, RejectQuoteRequestRequest):
        if not isinstance(body, Unset):
            _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, RejectQuoteRequestRequest):
        if not isinstance(body, Unset):
            _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PartnerQuoteRequestsRejectCreateResponse200
    | PartnerQuoteRequestsRejectCreateResponse400
    | PartnerQuoteRequestsRejectCreateResponse403
    | PartnerQuoteRequestsRejectCreateResponse404
    | None
):
    if response.status_code == 200:
        response_200 = PartnerQuoteRequestsRejectCreateResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = PartnerQuoteRequestsRejectCreateResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 403:
        response_403 = PartnerQuoteRequestsRejectCreateResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PartnerQuoteRequestsRejectCreateResponse404.from_dict(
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
    PartnerQuoteRequestsRejectCreateResponse200
    | PartnerQuoteRequestsRejectCreateResponse400
    | PartnerQuoteRequestsRejectCreateResponse403
    | PartnerQuoteRequestsRejectCreateResponse404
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
    body: RejectQuoteRequestRequest
    | RejectQuoteRequestRequest
    | RejectQuoteRequestRequest
    | Unset = UNSET,
) -> Response[
    PartnerQuoteRequestsRejectCreateResponse200
    | PartnerQuoteRequestsRejectCreateResponse400
    | PartnerQuoteRequestsRejectCreateResponse403
    | PartnerQuoteRequestsRejectCreateResponse404
]:
    """Reject quote request

     Reject a quote request. Quote request must be in NEW or IN_PROGRESS status.

    Args:
        quote_request_id (UUID):
        body (RejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request.
        body (RejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request.
        body (RejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PartnerQuoteRequestsRejectCreateResponse200 | PartnerQuoteRequestsRejectCreateResponse400 | PartnerQuoteRequestsRejectCreateResponse403 | PartnerQuoteRequestsRejectCreateResponse404]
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
    body: RejectQuoteRequestRequest
    | RejectQuoteRequestRequest
    | RejectQuoteRequestRequest
    | Unset = UNSET,
) -> (
    PartnerQuoteRequestsRejectCreateResponse200
    | PartnerQuoteRequestsRejectCreateResponse400
    | PartnerQuoteRequestsRejectCreateResponse403
    | PartnerQuoteRequestsRejectCreateResponse404
    | None
):
    """Reject quote request

     Reject a quote request. Quote request must be in NEW or IN_PROGRESS status.

    Args:
        quote_request_id (UUID):
        body (RejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request.
        body (RejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request.
        body (RejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PartnerQuoteRequestsRejectCreateResponse200 | PartnerQuoteRequestsRejectCreateResponse400 | PartnerQuoteRequestsRejectCreateResponse403 | PartnerQuoteRequestsRejectCreateResponse404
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
    body: RejectQuoteRequestRequest
    | RejectQuoteRequestRequest
    | RejectQuoteRequestRequest
    | Unset = UNSET,
) -> Response[
    PartnerQuoteRequestsRejectCreateResponse200
    | PartnerQuoteRequestsRejectCreateResponse400
    | PartnerQuoteRequestsRejectCreateResponse403
    | PartnerQuoteRequestsRejectCreateResponse404
]:
    """Reject quote request

     Reject a quote request. Quote request must be in NEW or IN_PROGRESS status.

    Args:
        quote_request_id (UUID):
        body (RejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request.
        body (RejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request.
        body (RejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PartnerQuoteRequestsRejectCreateResponse200 | PartnerQuoteRequestsRejectCreateResponse400 | PartnerQuoteRequestsRejectCreateResponse403 | PartnerQuoteRequestsRejectCreateResponse404]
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
    body: RejectQuoteRequestRequest
    | RejectQuoteRequestRequest
    | RejectQuoteRequestRequest
    | Unset = UNSET,
) -> (
    PartnerQuoteRequestsRejectCreateResponse200
    | PartnerQuoteRequestsRejectCreateResponse400
    | PartnerQuoteRequestsRejectCreateResponse403
    | PartnerQuoteRequestsRejectCreateResponse404
    | None
):
    """Reject quote request

     Reject a quote request. Quote request must be in NEW or IN_PROGRESS status.

    Args:
        quote_request_id (UUID):
        body (RejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request.
        body (RejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request.
        body (RejectQuoteRequestRequest | Unset): Serializer for rejecting a quote request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PartnerQuoteRequestsRejectCreateResponse200 | PartnerQuoteRequestsRejectCreateResponse400 | PartnerQuoteRequestsRejectCreateResponse403 | PartnerQuoteRequestsRejectCreateResponse404
    """

    return (
        await asyncio_detailed(
            quote_request_id=quote_request_id,
            client=client,
            body=body,
        )
    ).parsed
