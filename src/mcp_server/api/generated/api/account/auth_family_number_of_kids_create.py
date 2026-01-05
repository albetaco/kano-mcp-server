from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.number_of_kids import NumberOfKids
from ...models.number_of_kids_request import NumberOfKidsRequest
from ...types import UNSET, Response


def _get_kwargs(
    *,
    body: NumberOfKidsRequest
    | NumberOfKidsRequest
    | NumberOfKidsRequest
    | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/auth/family/number-of-kids/",
    }

    if isinstance(body, NumberOfKidsRequest):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, NumberOfKidsRequest):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, NumberOfKidsRequest):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> NumberOfKids | None:
    if response.status_code == 200:
        response_200 = NumberOfKids.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[NumberOfKids]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: NumberOfKidsRequest
    | NumberOfKidsRequest
    | NumberOfKidsRequest
    | Unset = UNSET,
) -> Response[NumberOfKids]:
    """Set number of kids

     Set authenticated user's number of kids.

    Args:
        body (NumberOfKidsRequest): Serializer for number of kids.
        body (NumberOfKidsRequest): Serializer for number of kids.
        body (NumberOfKidsRequest): Serializer for number of kids.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[NumberOfKids]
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
    body: NumberOfKidsRequest
    | NumberOfKidsRequest
    | NumberOfKidsRequest
    | Unset = UNSET,
) -> NumberOfKids | None:
    """Set number of kids

     Set authenticated user's number of kids.

    Args:
        body (NumberOfKidsRequest): Serializer for number of kids.
        body (NumberOfKidsRequest): Serializer for number of kids.
        body (NumberOfKidsRequest): Serializer for number of kids.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        NumberOfKids
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: NumberOfKidsRequest
    | NumberOfKidsRequest
    | NumberOfKidsRequest
    | Unset = UNSET,
) -> Response[NumberOfKids]:
    """Set number of kids

     Set authenticated user's number of kids.

    Args:
        body (NumberOfKidsRequest): Serializer for number of kids.
        body (NumberOfKidsRequest): Serializer for number of kids.
        body (NumberOfKidsRequest): Serializer for number of kids.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[NumberOfKids]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: NumberOfKidsRequest
    | NumberOfKidsRequest
    | NumberOfKidsRequest
    | Unset = UNSET,
) -> NumberOfKids | None:
    """Set number of kids

     Set authenticated user's number of kids.

    Args:
        body (NumberOfKidsRequest): Serializer for number of kids.
        body (NumberOfKidsRequest): Serializer for number of kids.
        body (NumberOfKidsRequest): Serializer for number of kids.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        NumberOfKids
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
