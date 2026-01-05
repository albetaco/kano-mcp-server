from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.family_add_kids_request import FamilyAddKidsRequest
from ...models.family_list import FamilyList
from ...types import UNSET, Response


def _get_kwargs(
    *,
    body: FamilyAddKidsRequest
    | FamilyAddKidsRequest
    | FamilyAddKidsRequest
    | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/auth/family/kids/",
    }

    if isinstance(body, FamilyAddKidsRequest):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, FamilyAddKidsRequest):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, FamilyAddKidsRequest):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> FamilyList | None:
    if response.status_code == 201:
        response_201 = FamilyList.from_dict(response.json())

        return response_201

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[FamilyList]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: FamilyAddKidsRequest
    | FamilyAddKidsRequest
    | FamilyAddKidsRequest
    | Unset = UNSET,
) -> Response[FamilyList]:
    """Add kids

     Add kids to authenticated user's family.

    Args:
        body (FamilyAddKidsRequest): Serializer for adding kids.
        body (FamilyAddKidsRequest): Serializer for adding kids.
        body (FamilyAddKidsRequest): Serializer for adding kids.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[FamilyList]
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
    body: FamilyAddKidsRequest
    | FamilyAddKidsRequest
    | FamilyAddKidsRequest
    | Unset = UNSET,
) -> FamilyList | None:
    """Add kids

     Add kids to authenticated user's family.

    Args:
        body (FamilyAddKidsRequest): Serializer for adding kids.
        body (FamilyAddKidsRequest): Serializer for adding kids.
        body (FamilyAddKidsRequest): Serializer for adding kids.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        FamilyList
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: FamilyAddKidsRequest
    | FamilyAddKidsRequest
    | FamilyAddKidsRequest
    | Unset = UNSET,
) -> Response[FamilyList]:
    """Add kids

     Add kids to authenticated user's family.

    Args:
        body (FamilyAddKidsRequest): Serializer for adding kids.
        body (FamilyAddKidsRequest): Serializer for adding kids.
        body (FamilyAddKidsRequest): Serializer for adding kids.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[FamilyList]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: FamilyAddKidsRequest
    | FamilyAddKidsRequest
    | FamilyAddKidsRequest
    | Unset = UNSET,
) -> FamilyList | None:
    """Add kids

     Add kids to authenticated user's family.

    Args:
        body (FamilyAddKidsRequest): Serializer for adding kids.
        body (FamilyAddKidsRequest): Serializer for adding kids.
        body (FamilyAddKidsRequest): Serializer for adding kids.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        FamilyList
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
