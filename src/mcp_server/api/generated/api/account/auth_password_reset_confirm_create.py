from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.auth_password_reset_confirm_create_response_200 import (
    AuthPasswordResetConfirmCreateResponse200,
)
from ...models.password_reset_confirm_request import PasswordResetConfirmRequest
from ...types import UNSET, Response


def _get_kwargs(
    *,
    body: (
        PasswordResetConfirmRequest
        | PasswordResetConfirmRequest
        | PasswordResetConfirmRequest
        | Unset
    ) = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/auth/password/reset/confirm/",
    }

    if isinstance(body, PasswordResetConfirmRequest):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, PasswordResetConfirmRequest):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, PasswordResetConfirmRequest):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AuthPasswordResetConfirmCreateResponse200 | None:
    if response.status_code == 200:
        response_200 = AuthPasswordResetConfirmCreateResponse200.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[AuthPasswordResetConfirmCreateResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: (
        PasswordResetConfirmRequest
        | PasswordResetConfirmRequest
        | PasswordResetConfirmRequest
        | Unset
    ) = UNSET,
) -> Response[AuthPasswordResetConfirmCreateResponse200]:
    """Confirm password reset

     Confirm password reset with token and set new password.

    Args:
        body (PasswordResetConfirmRequest): Serializer for password reset confirmation.
        body (PasswordResetConfirmRequest): Serializer for password reset confirmation.
        body (PasswordResetConfirmRequest): Serializer for password reset confirmation.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AuthPasswordResetConfirmCreateResponse200]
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
    client: AuthenticatedClient | Client,
    body: (
        PasswordResetConfirmRequest
        | PasswordResetConfirmRequest
        | PasswordResetConfirmRequest
        | Unset
    ) = UNSET,
) -> AuthPasswordResetConfirmCreateResponse200 | None:
    """Confirm password reset

     Confirm password reset with token and set new password.

    Args:
        body (PasswordResetConfirmRequest): Serializer for password reset confirmation.
        body (PasswordResetConfirmRequest): Serializer for password reset confirmation.
        body (PasswordResetConfirmRequest): Serializer for password reset confirmation.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AuthPasswordResetConfirmCreateResponse200
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: (
        PasswordResetConfirmRequest
        | PasswordResetConfirmRequest
        | PasswordResetConfirmRequest
        | Unset
    ) = UNSET,
) -> Response[AuthPasswordResetConfirmCreateResponse200]:
    """Confirm password reset

     Confirm password reset with token and set new password.

    Args:
        body (PasswordResetConfirmRequest): Serializer for password reset confirmation.
        body (PasswordResetConfirmRequest): Serializer for password reset confirmation.
        body (PasswordResetConfirmRequest): Serializer for password reset confirmation.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AuthPasswordResetConfirmCreateResponse200]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: (
        PasswordResetConfirmRequest
        | PasswordResetConfirmRequest
        | PasswordResetConfirmRequest
        | Unset
    ) = UNSET,
) -> AuthPasswordResetConfirmCreateResponse200 | None:
    """Confirm password reset

     Confirm password reset with token and set new password.

    Args:
        body (PasswordResetConfirmRequest): Serializer for password reset confirmation.
        body (PasswordResetConfirmRequest): Serializer for password reset confirmation.
        body (PasswordResetConfirmRequest): Serializer for password reset confirmation.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AuthPasswordResetConfirmCreateResponse200
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
