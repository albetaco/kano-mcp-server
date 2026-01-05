from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...models.respond_to_invitation_request import RespondToInvitationRequest
from ...types import UNSET, Response


def _get_kwargs(
    venue_slug: str,
    invitation_id: UUID,
    *,
    body: (
        RespondToInvitationRequest | RespondToInvitationRequest | RespondToInvitationRequest | Unset
    ) = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/manager/venues/{venue_slug}/invitations/{invitation_id}/".format(
            venue_slug=quote(str(venue_slug), safe=""),
            invitation_id=quote(str(invitation_id), safe=""),
        ),
    }

    if isinstance(body, RespondToInvitationRequest):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, RespondToInvitationRequest):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, RespondToInvitationRequest):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> APIResponse | None:
    if response.status_code == 200:
        response_200 = APIResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = APIResponse.from_dict(response.json())

        return response_400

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
) -> Response[APIResponse]:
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
    body: (
        RespondToInvitationRequest | RespondToInvitationRequest | RespondToInvitationRequest | Unset
    ) = UNSET,
) -> Response[APIResponse]:
    """Respond to invitation

     Accept or decline a manager invitation. Only the invited user can respond to their invitation.

    Args:
        venue_slug (str):
        invitation_id (UUID):
        body (RespondToInvitationRequest): Serializer for responding to an invitation.
        body (RespondToInvitationRequest): Serializer for responding to an invitation.
        body (RespondToInvitationRequest): Serializer for responding to an invitation.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        venue_slug=venue_slug,
        invitation_id=invitation_id,
        body=body,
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
    body: (
        RespondToInvitationRequest | RespondToInvitationRequest | RespondToInvitationRequest | Unset
    ) = UNSET,
) -> APIResponse | None:
    """Respond to invitation

     Accept or decline a manager invitation. Only the invited user can respond to their invitation.

    Args:
        venue_slug (str):
        invitation_id (UUID):
        body (RespondToInvitationRequest): Serializer for responding to an invitation.
        body (RespondToInvitationRequest): Serializer for responding to an invitation.
        body (RespondToInvitationRequest): Serializer for responding to an invitation.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return sync_detailed(
        venue_slug=venue_slug,
        invitation_id=invitation_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    venue_slug: str,
    invitation_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        RespondToInvitationRequest | RespondToInvitationRequest | RespondToInvitationRequest | Unset
    ) = UNSET,
) -> Response[APIResponse]:
    """Respond to invitation

     Accept or decline a manager invitation. Only the invited user can respond to their invitation.

    Args:
        venue_slug (str):
        invitation_id (UUID):
        body (RespondToInvitationRequest): Serializer for responding to an invitation.
        body (RespondToInvitationRequest): Serializer for responding to an invitation.
        body (RespondToInvitationRequest): Serializer for responding to an invitation.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        venue_slug=venue_slug,
        invitation_id=invitation_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    venue_slug: str,
    invitation_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        RespondToInvitationRequest | RespondToInvitationRequest | RespondToInvitationRequest | Unset
    ) = UNSET,
) -> APIResponse | None:
    """Respond to invitation

     Accept or decline a manager invitation. Only the invited user can respond to their invitation.

    Args:
        venue_slug (str):
        invitation_id (UUID):
        body (RespondToInvitationRequest): Serializer for responding to an invitation.
        body (RespondToInvitationRequest): Serializer for responding to an invitation.
        body (RespondToInvitationRequest): Serializer for responding to an invitation.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return (
        await asyncio_detailed(
            venue_slug=venue_slug,
            invitation_id=invitation_id,
            client=client,
            body=body,
        )
    ).parsed
