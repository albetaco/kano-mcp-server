from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...models.patched_service_update_request import PatchedServiceUpdateRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
    venue_slug: str,
    service_id: UUID,
    *,
    body: (
        PatchedServiceUpdateRequest
        | PatchedServiceUpdateRequest
        | PatchedServiceUpdateRequest
        | Unset
    ) = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/api/v1/mobile/manager/venues/{venue_slug}/services/{service_id}/".format(
            venue_slug=quote(str(venue_slug), safe=""),
            service_id=quote(str(service_id), safe=""),
        ),
    }

    if isinstance(body, PatchedServiceUpdateRequest):
        if not isinstance(body, Unset):
            _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, PatchedServiceUpdateRequest):
        if not isinstance(body, Unset):
            _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, PatchedServiceUpdateRequest):
        if not isinstance(body, Unset):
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
    service_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        PatchedServiceUpdateRequest
        | PatchedServiceUpdateRequest
        | PatchedServiceUpdateRequest
        | Unset
    ) = UNSET,
) -> Response[APIResponse]:
    """Get service details

     Get details of a specific service.

    Args:
        venue_slug (str):
        service_id (UUID):
        body (PatchedServiceUpdateRequest | Unset): Serializer for updating services (partial
            updates supported).
        body (PatchedServiceUpdateRequest | Unset): Serializer for updating services (partial
            updates supported).
        body (PatchedServiceUpdateRequest | Unset): Serializer for updating services (partial
            updates supported).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        venue_slug=venue_slug,
        service_id=service_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    venue_slug: str,
    service_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        PatchedServiceUpdateRequest
        | PatchedServiceUpdateRequest
        | PatchedServiceUpdateRequest
        | Unset
    ) = UNSET,
) -> APIResponse | None:
    """Get service details

     Get details of a specific service.

    Args:
        venue_slug (str):
        service_id (UUID):
        body (PatchedServiceUpdateRequest | Unset): Serializer for updating services (partial
            updates supported).
        body (PatchedServiceUpdateRequest | Unset): Serializer for updating services (partial
            updates supported).
        body (PatchedServiceUpdateRequest | Unset): Serializer for updating services (partial
            updates supported).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return sync_detailed(
        venue_slug=venue_slug,
        service_id=service_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    venue_slug: str,
    service_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        PatchedServiceUpdateRequest
        | PatchedServiceUpdateRequest
        | PatchedServiceUpdateRequest
        | Unset
    ) = UNSET,
) -> Response[APIResponse]:
    """Get service details

     Get details of a specific service.

    Args:
        venue_slug (str):
        service_id (UUID):
        body (PatchedServiceUpdateRequest | Unset): Serializer for updating services (partial
            updates supported).
        body (PatchedServiceUpdateRequest | Unset): Serializer for updating services (partial
            updates supported).
        body (PatchedServiceUpdateRequest | Unset): Serializer for updating services (partial
            updates supported).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        venue_slug=venue_slug,
        service_id=service_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    venue_slug: str,
    service_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        PatchedServiceUpdateRequest
        | PatchedServiceUpdateRequest
        | PatchedServiceUpdateRequest
        | Unset
    ) = UNSET,
) -> APIResponse | None:
    """Get service details

     Get details of a specific service.

    Args:
        venue_slug (str):
        service_id (UUID):
        body (PatchedServiceUpdateRequest | Unset): Serializer for updating services (partial
            updates supported).
        body (PatchedServiceUpdateRequest | Unset): Serializer for updating services (partial
            updates supported).
        body (PatchedServiceUpdateRequest | Unset): Serializer for updating services (partial
            updates supported).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return (
        await asyncio_detailed(
            venue_slug=venue_slug,
            service_id=service_id,
            client=client,
            body=body,
        )
    ).parsed
