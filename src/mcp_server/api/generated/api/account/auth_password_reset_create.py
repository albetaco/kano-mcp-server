from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.auth_password_reset_create_response_200 import AuthPasswordResetCreateResponse200
from ...models.password_reset_request_request import PasswordResetRequestRequest
from ...types import UNSET, Response


def _get_kwargs(
    *,
    body: (
        PasswordResetRequestRequest
        | PasswordResetRequestRequest
        | PasswordResetRequestRequest
        | Unset
    ) = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/auth/password/reset/",
    }

    if isinstance(body, PasswordResetRequestRequest):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, PasswordResetRequestRequest):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, PasswordResetRequestRequest):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AuthPasswordResetCreateResponse200 | None:
    if response.status_code == 200:
        response_200 = AuthPasswordResetCreateResponse200.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[AuthPasswordResetCreateResponse200]:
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
        PasswordResetRequestRequest
        | PasswordResetRequestRequest
        | PasswordResetRequestRequest
        | Unset
    ) = UNSET,
) -> Response[AuthPasswordResetCreateResponse200]:
    """Request password reset

     Request a password reset link via email. Always returns success for security.

    Args:
        body (PasswordResetRequestRequest): Serializer for password reset request.
        body (PasswordResetRequestRequest): Serializer for password reset request.
        body (PasswordResetRequestRequest): Serializer for password reset request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AuthPasswordResetCreateResponse200]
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
        PasswordResetRequestRequest
        | PasswordResetRequestRequest
        | PasswordResetRequestRequest
        | Unset
    ) = UNSET,
) -> AuthPasswordResetCreateResponse200 | None:
    """Request password reset

     Request a password reset link via email. Always returns success for security.

    Args:
        body (PasswordResetRequestRequest): Serializer for password reset request.
        body (PasswordResetRequestRequest): Serializer for password reset request.
        body (PasswordResetRequestRequest): Serializer for password reset request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AuthPasswordResetCreateResponse200
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: (
        PasswordResetRequestRequest
        | PasswordResetRequestRequest
        | PasswordResetRequestRequest
        | Unset
    ) = UNSET,
) -> Response[AuthPasswordResetCreateResponse200]:
    """Request password reset

     Request a password reset link via email. Always returns success for security.

    Args:
        body (PasswordResetRequestRequest): Serializer for password reset request.
        body (PasswordResetRequestRequest): Serializer for password reset request.
        body (PasswordResetRequestRequest): Serializer for password reset request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AuthPasswordResetCreateResponse200]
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
        PasswordResetRequestRequest
        | PasswordResetRequestRequest
        | PasswordResetRequestRequest
        | Unset
    ) = UNSET,
) -> AuthPasswordResetCreateResponse200 | None:
    """Request password reset

     Request a password reset link via email. Always returns success for security.

    Args:
        body (PasswordResetRequestRequest): Serializer for password reset request.
        body (PasswordResetRequestRequest): Serializer for password reset request.
        body (PasswordResetRequestRequest): Serializer for password reset request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AuthPasswordResetCreateResponse200
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
