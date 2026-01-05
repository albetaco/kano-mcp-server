from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote
from uuid import UUID

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...types import Response


def _get_kwargs(
    venue_slug: str,
    invitation_id: UUID,
) -> dict[str, Any]:
    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/api/v1/mobile/manager/venues/{venue_slug}/invitations/{invitation_id}/".format(
            venue_slug=quote(str(venue_slug), safe=""),
            invitation_id=quote(str(invitation_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> APIResponse | Any | None:
    if response.status_code == 204:
        response_204 = cast(Any, None)
        return response_204

    if response.status_code == 403:
        response_403 = APIResponse.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = APIResponse.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[APIResponse | Any]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    venue_slug: str,
    invitation_id: UUID,
    *,
    client: AuthenticatedClient,
) -> Response[APIResponse | Any]:
    """Delete invitation

     Cancel a pending manager invitation. Only venue owners can delete invitations.

    Args:
        venue_slug (str):
        invitation_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse | Any]
    """

    kwargs = _get_kwargs(
        venue_slug=venue_slug,
        invitation_id=invitation_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    venue_slug: str,
    invitation_id: UUID,
    *,
    client: AuthenticatedClient,
) -> APIResponse | Any | None:
    """Delete invitation

     Cancel a pending manager invitation. Only venue owners can delete invitations.

    Args:
        venue_slug (str):
        invitation_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse | Any
    """

    return sync_detailed(
        venue_slug=venue_slug,
        invitation_id=invitation_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    venue_slug: str,
    invitation_id: UUID,
    *,
    client: AuthenticatedClient,
) -> Response[APIResponse | Any]:
    """Delete invitation

     Cancel a pending manager invitation. Only venue owners can delete invitations.

    Args:
        venue_slug (str):
        invitation_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse | Any]
    """

    kwargs = _get_kwargs(
        venue_slug=venue_slug,
        invitation_id=invitation_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    venue_slug: str,
    invitation_id: UUID,
    *,
    client: AuthenticatedClient,
) -> APIResponse | Any | None:
    """Delete invitation

     Cancel a pending manager invitation. Only venue owners can delete invitations.

    Args:
        venue_slug (str):
        invitation_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse | Any
    """

    return (
        await asyncio_detailed(
            venue_slug=venue_slug,
            invitation_id=invitation_id,
            client=client,
        )
    ).parsed
