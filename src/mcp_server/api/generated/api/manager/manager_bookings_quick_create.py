from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...models.quick_booking_request_request import QuickBookingRequestRequest
from ...types import UNSET, Response


def _get_kwargs(
    *,
    body: (
        QuickBookingRequestRequest | QuickBookingRequestRequest | QuickBookingRequestRequest | Unset
    ) = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/manager/bookings/quick/",
    }

    if isinstance(body, QuickBookingRequestRequest):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, QuickBookingRequestRequest):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, QuickBookingRequestRequest):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> APIResponse | None:
    if response.status_code == 201:
        response_201 = APIResponse.from_dict(response.json())

        return response_201

    if response.status_code == 400:
        response_400 = APIResponse.from_dict(response.json())

        return response_400

    if response.status_code == 403:
        response_403 = APIResponse.from_dict(response.json())

        return response_403

    if response.status_code == 500:
        response_500 = APIResponse.from_dict(response.json())

        return response_500

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[APIResponse]:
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
        QuickBookingRequestRequest | QuickBookingRequestRequest | QuickBookingRequestRequest | Unset
    ) = UNSET,
) -> Response[APIResponse]:
    """Create quick booking

     Create a quick booking (manager-created booking that is immediately confirmed). Price is calculated
    automatically based on duration and space hourly rate.

    Args:
        body (QuickBookingRequestRequest): Serializer for quick booking creation request.
        body (QuickBookingRequestRequest): Serializer for quick booking creation request.
        body (QuickBookingRequestRequest): Serializer for quick booking creation request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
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
        QuickBookingRequestRequest | QuickBookingRequestRequest | QuickBookingRequestRequest | Unset
    ) = UNSET,
) -> APIResponse | None:
    """Create quick booking

     Create a quick booking (manager-created booking that is immediately confirmed). Price is calculated
    automatically based on duration and space hourly rate.

    Args:
        body (QuickBookingRequestRequest): Serializer for quick booking creation request.
        body (QuickBookingRequestRequest): Serializer for quick booking creation request.
        body (QuickBookingRequestRequest): Serializer for quick booking creation request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: (
        QuickBookingRequestRequest | QuickBookingRequestRequest | QuickBookingRequestRequest | Unset
    ) = UNSET,
) -> Response[APIResponse]:
    """Create quick booking

     Create a quick booking (manager-created booking that is immediately confirmed). Price is calculated
    automatically based on duration and space hourly rate.

    Args:
        body (QuickBookingRequestRequest): Serializer for quick booking creation request.
        body (QuickBookingRequestRequest): Serializer for quick booking creation request.
        body (QuickBookingRequestRequest): Serializer for quick booking creation request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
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
        QuickBookingRequestRequest | QuickBookingRequestRequest | QuickBookingRequestRequest | Unset
    ) = UNSET,
) -> APIResponse | None:
    """Create quick booking

     Create a quick booking (manager-created booking that is immediately confirmed). Price is calculated
    automatically based on duration and space hourly rate.

    Args:
        body (QuickBookingRequestRequest): Serializer for quick booking creation request.
        body (QuickBookingRequestRequest): Serializer for quick booking creation request.
        body (QuickBookingRequestRequest): Serializer for quick booking creation request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
