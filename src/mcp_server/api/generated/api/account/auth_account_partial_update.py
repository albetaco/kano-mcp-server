from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.account_detail import AccountDetail
from ...models.patched_account_update_request import PatchedAccountUpdateRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: (
        PatchedAccountUpdateRequest
        | PatchedAccountUpdateRequest
        | PatchedAccountUpdateRequest
        | Unset
    ) = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/api/v1/mobile/auth/account/",
    }

    if isinstance(body, PatchedAccountUpdateRequest):
        if not isinstance(body, Unset):
            _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, PatchedAccountUpdateRequest):
        if not isinstance(body, Unset):
            _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, PatchedAccountUpdateRequest):
        if not isinstance(body, Unset):
            _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AccountDetail | None:
    if response.status_code == 200:
        response_200 = AccountDetail.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[AccountDetail]:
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
        PatchedAccountUpdateRequest
        | PatchedAccountUpdateRequest
        | PatchedAccountUpdateRequest
        | Unset
    ) = UNSET,
) -> Response[AccountDetail]:
    """Update account

     Update authenticated user's account information (first_name, last_name, phone).

    Args:
        body (PatchedAccountUpdateRequest | Unset): Serializer for updating account (partial
            updates supported).
        body (PatchedAccountUpdateRequest | Unset): Serializer for updating account (partial
            updates supported).
        body (PatchedAccountUpdateRequest | Unset): Serializer for updating account (partial
            updates supported).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountDetail]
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
        PatchedAccountUpdateRequest
        | PatchedAccountUpdateRequest
        | PatchedAccountUpdateRequest
        | Unset
    ) = UNSET,
) -> AccountDetail | None:
    """Update account

     Update authenticated user's account information (first_name, last_name, phone).

    Args:
        body (PatchedAccountUpdateRequest | Unset): Serializer for updating account (partial
            updates supported).
        body (PatchedAccountUpdateRequest | Unset): Serializer for updating account (partial
            updates supported).
        body (PatchedAccountUpdateRequest | Unset): Serializer for updating account (partial
            updates supported).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountDetail
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: (
        PatchedAccountUpdateRequest
        | PatchedAccountUpdateRequest
        | PatchedAccountUpdateRequest
        | Unset
    ) = UNSET,
) -> Response[AccountDetail]:
    """Update account

     Update authenticated user's account information (first_name, last_name, phone).

    Args:
        body (PatchedAccountUpdateRequest | Unset): Serializer for updating account (partial
            updates supported).
        body (PatchedAccountUpdateRequest | Unset): Serializer for updating account (partial
            updates supported).
        body (PatchedAccountUpdateRequest | Unset): Serializer for updating account (partial
            updates supported).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountDetail]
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
        PatchedAccountUpdateRequest
        | PatchedAccountUpdateRequest
        | PatchedAccountUpdateRequest
        | Unset
    ) = UNSET,
) -> AccountDetail | None:
    """Update account

     Update authenticated user's account information (first_name, last_name, phone).

    Args:
        body (PatchedAccountUpdateRequest | Unset): Serializer for updating account (partial
            updates supported).
        body (PatchedAccountUpdateRequest | Unset): Serializer for updating account (partial
            updates supported).
        body (PatchedAccountUpdateRequest | Unset): Serializer for updating account (partial
            updates supported).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountDetail
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
