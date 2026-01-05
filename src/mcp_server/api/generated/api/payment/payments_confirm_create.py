from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.confirm_payment_request_request import ConfirmPaymentRequestRequest
from ...models.confirm_payment_response import ConfirmPaymentResponse
from ...types import UNSET, Response


def _get_kwargs(
    *,
    body: (
        ConfirmPaymentRequestRequest
        | ConfirmPaymentRequestRequest
        | ConfirmPaymentRequestRequest
        | Unset
    ) = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/payments/confirm/",
    }

    if isinstance(body, ConfirmPaymentRequestRequest):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, ConfirmPaymentRequestRequest):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, ConfirmPaymentRequestRequest):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ConfirmPaymentResponse | None:
    if response.status_code == 200:
        response_200 = ConfirmPaymentResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = ConfirmPaymentResponse.from_dict(response.json())

        return response_400

    if response.status_code == 403:
        response_403 = ConfirmPaymentResponse.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = ConfirmPaymentResponse.from_dict(response.json())

        return response_404

    if response.status_code == 500:
        response_500 = ConfirmPaymentResponse.from_dict(response.json())

        return response_500

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[ConfirmPaymentResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: (
        ConfirmPaymentRequestRequest
        | ConfirmPaymentRequestRequest
        | ConfirmPaymentRequestRequest
        | Unset
    ) = UNSET,
) -> Response[ConfirmPaymentResponse]:
    """Confirm payment

     Confirm a successful Stripe PaymentIntent for a booking. Validates payment intent, verifies
    permissions, and confirms the booking.

    Args:
        body (ConfirmPaymentRequestRequest): Serializer for confirm payment request.
        body (ConfirmPaymentRequestRequest): Serializer for confirm payment request.
        body (ConfirmPaymentRequestRequest): Serializer for confirm payment request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ConfirmPaymentResponse]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    body: (
        ConfirmPaymentRequestRequest
        | ConfirmPaymentRequestRequest
        | ConfirmPaymentRequestRequest
        | Unset
    ) = UNSET,
) -> ConfirmPaymentResponse | None:
    """Confirm payment

     Confirm a successful Stripe PaymentIntent for a booking. Validates payment intent, verifies
    permissions, and confirms the booking.

    Args:
        body (ConfirmPaymentRequestRequest): Serializer for confirm payment request.
        body (ConfirmPaymentRequestRequest): Serializer for confirm payment request.
        body (ConfirmPaymentRequestRequest): Serializer for confirm payment request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ConfirmPaymentResponse
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: (
        ConfirmPaymentRequestRequest
        | ConfirmPaymentRequestRequest
        | ConfirmPaymentRequestRequest
        | Unset
    ) = UNSET,
) -> Response[ConfirmPaymentResponse]:
    """Confirm payment

     Confirm a successful Stripe PaymentIntent for a booking. Validates payment intent, verifies
    permissions, and confirms the booking.

    Args:
        body (ConfirmPaymentRequestRequest): Serializer for confirm payment request.
        body (ConfirmPaymentRequestRequest): Serializer for confirm payment request.
        body (ConfirmPaymentRequestRequest): Serializer for confirm payment request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ConfirmPaymentResponse]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: (
        ConfirmPaymentRequestRequest
        | ConfirmPaymentRequestRequest
        | ConfirmPaymentRequestRequest
        | Unset
    ) = UNSET,
) -> ConfirmPaymentResponse | None:
    """Confirm payment

     Confirm a successful Stripe PaymentIntent for a booking. Validates payment intent, verifies
    permissions, and confirms the booking.

    Args:
        body (ConfirmPaymentRequestRequest): Serializer for confirm payment request.
        body (ConfirmPaymentRequestRequest): Serializer for confirm payment request.
        body (ConfirmPaymentRequestRequest): Serializer for confirm payment request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ConfirmPaymentResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
