from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.auth_password_set_request_create_response_200 import (
    AuthPasswordSetRequestCreateResponse200,
)
from ...models.password_set_request_request import PasswordSetRequestRequest
from ...types import UNSET, Response


def _get_kwargs(
    *,
    body: PasswordSetRequestRequest
    | PasswordSetRequestRequest
    | PasswordSetRequestRequest
    | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/auth/password/set-request/",
    }

    if isinstance(body, PasswordSetRequestRequest):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, PasswordSetRequestRequest):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, PasswordSetRequestRequest):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AuthPasswordSetRequestCreateResponse200 | None:
    if response.status_code == 200:
        response_200 = AuthPasswordSetRequestCreateResponse200.from_dict(
            response.json()
        )

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[AuthPasswordSetRequestCreateResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: PasswordSetRequestRequest
    | PasswordSetRequestRequest
    | PasswordSetRequestRequest
    | Unset = UNSET,
) -> Response[AuthPasswordSetRequestCreateResponse200]:
    """Request password set

     Request a password set link for OAuth users who don't have a password yet.

    Args:
        body (PasswordSetRequestRequest): Serializer for password set request (for OAuth users).
        body (PasswordSetRequestRequest): Serializer for password set request (for OAuth users).
        body (PasswordSetRequestRequest): Serializer for password set request (for OAuth users).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AuthPasswordSetRequestCreateResponse200]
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
    body: PasswordSetRequestRequest
    | PasswordSetRequestRequest
    | PasswordSetRequestRequest
    | Unset = UNSET,
) -> AuthPasswordSetRequestCreateResponse200 | None:
    """Request password set

     Request a password set link for OAuth users who don't have a password yet.

    Args:
        body (PasswordSetRequestRequest): Serializer for password set request (for OAuth users).
        body (PasswordSetRequestRequest): Serializer for password set request (for OAuth users).
        body (PasswordSetRequestRequest): Serializer for password set request (for OAuth users).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AuthPasswordSetRequestCreateResponse200
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: PasswordSetRequestRequest
    | PasswordSetRequestRequest
    | PasswordSetRequestRequest
    | Unset = UNSET,
) -> Response[AuthPasswordSetRequestCreateResponse200]:
    """Request password set

     Request a password set link for OAuth users who don't have a password yet.

    Args:
        body (PasswordSetRequestRequest): Serializer for password set request (for OAuth users).
        body (PasswordSetRequestRequest): Serializer for password set request (for OAuth users).
        body (PasswordSetRequestRequest): Serializer for password set request (for OAuth users).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AuthPasswordSetRequestCreateResponse200]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: PasswordSetRequestRequest
    | PasswordSetRequestRequest
    | PasswordSetRequestRequest
    | Unset = UNSET,
) -> AuthPasswordSetRequestCreateResponse200 | None:
    """Request password set

     Request a password set link for OAuth users who don't have a password yet.

    Args:
        body (PasswordSetRequestRequest): Serializer for password set request (for OAuth users).
        body (PasswordSetRequestRequest): Serializer for password set request (for OAuth users).
        body (PasswordSetRequestRequest): Serializer for password set request (for OAuth users).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AuthPasswordSetRequestCreateResponse200
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
