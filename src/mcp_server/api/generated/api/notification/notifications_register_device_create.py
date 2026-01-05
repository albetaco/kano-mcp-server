from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.notifications_register_device_create_response_400 import (
    NotificationsRegisterDeviceCreateResponse400,
)
from ...models.register_device_request_request import RegisterDeviceRequestRequest
from ...models.register_device_response import RegisterDeviceResponse
from ...types import UNSET, Response


def _get_kwargs(
    *,
    body: (
        RegisterDeviceRequestRequest
        | RegisterDeviceRequestRequest
        | RegisterDeviceRequestRequest
        | Unset
    ) = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/notifications/register-device/",
    }

    if isinstance(body, RegisterDeviceRequestRequest):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, RegisterDeviceRequestRequest):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, RegisterDeviceRequestRequest):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> NotificationsRegisterDeviceCreateResponse400 | RegisterDeviceResponse | None:
    if response.status_code == 200:
        response_200 = RegisterDeviceResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = NotificationsRegisterDeviceCreateResponse400.from_dict(response.json())

        return response_400

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[NotificationsRegisterDeviceCreateResponse400 | RegisterDeviceResponse]:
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
        RegisterDeviceRequestRequest
        | RegisterDeviceRequestRequest
        | RegisterDeviceRequestRequest
        | Unset
    ) = UNSET,
) -> Response[NotificationsRegisterDeviceCreateResponse400 | RegisterDeviceResponse]:
    """Register device for push notifications

     Register a device token for push notifications. If device token already exists, it is transferred to
    the current user.

    Args:
        body (RegisterDeviceRequestRequest): Serializer for device registration request.
        body (RegisterDeviceRequestRequest): Serializer for device registration request.
        body (RegisterDeviceRequestRequest): Serializer for device registration request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[NotificationsRegisterDeviceCreateResponse400 | RegisterDeviceResponse]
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
        RegisterDeviceRequestRequest
        | RegisterDeviceRequestRequest
        | RegisterDeviceRequestRequest
        | Unset
    ) = UNSET,
) -> NotificationsRegisterDeviceCreateResponse400 | RegisterDeviceResponse | None:
    """Register device for push notifications

     Register a device token for push notifications. If device token already exists, it is transferred to
    the current user.

    Args:
        body (RegisterDeviceRequestRequest): Serializer for device registration request.
        body (RegisterDeviceRequestRequest): Serializer for device registration request.
        body (RegisterDeviceRequestRequest): Serializer for device registration request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        NotificationsRegisterDeviceCreateResponse400 | RegisterDeviceResponse
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: (
        RegisterDeviceRequestRequest
        | RegisterDeviceRequestRequest
        | RegisterDeviceRequestRequest
        | Unset
    ) = UNSET,
) -> Response[NotificationsRegisterDeviceCreateResponse400 | RegisterDeviceResponse]:
    """Register device for push notifications

     Register a device token for push notifications. If device token already exists, it is transferred to
    the current user.

    Args:
        body (RegisterDeviceRequestRequest): Serializer for device registration request.
        body (RegisterDeviceRequestRequest): Serializer for device registration request.
        body (RegisterDeviceRequestRequest): Serializer for device registration request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[NotificationsRegisterDeviceCreateResponse400 | RegisterDeviceResponse]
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
        RegisterDeviceRequestRequest
        | RegisterDeviceRequestRequest
        | RegisterDeviceRequestRequest
        | Unset
    ) = UNSET,
) -> NotificationsRegisterDeviceCreateResponse400 | RegisterDeviceResponse | None:
    """Register device for push notifications

     Register a device token for push notifications. If device token already exists, it is transferred to
    the current user.

    Args:
        body (RegisterDeviceRequestRequest): Serializer for device registration request.
        body (RegisterDeviceRequestRequest): Serializer for device registration request.
        body (RegisterDeviceRequestRequest): Serializer for device registration request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        NotificationsRegisterDeviceCreateResponse400 | RegisterDeviceResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
