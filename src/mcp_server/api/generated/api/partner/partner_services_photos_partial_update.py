from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...models.patched_service_photo_update_request import PatchedServicePhotoUpdateRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
    photo_id: UUID,
    *,
    body: (
        PatchedServicePhotoUpdateRequest
        | PatchedServicePhotoUpdateRequest
        | PatchedServicePhotoUpdateRequest
        | Unset
    ) = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/api/v1/mobile/partner/services/photos/{photo_id}/".format(
            photo_id=quote(str(photo_id), safe=""),
        ),
    }

    if isinstance(body, PatchedServicePhotoUpdateRequest):
        if not isinstance(body, Unset):
            _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, PatchedServicePhotoUpdateRequest):
        if not isinstance(body, Unset):
            _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, PatchedServicePhotoUpdateRequest):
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
    photo_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        PatchedServicePhotoUpdateRequest
        | PatchedServicePhotoUpdateRequest
        | PatchedServicePhotoUpdateRequest
        | Unset
    ) = UNSET,
) -> Response[APIResponse]:
    """Update service photo

     Update photo metadata (caption, order).

    Args:
        photo_id (UUID):
        body (PatchedServicePhotoUpdateRequest | Unset): Serializer for updating service photos
            (partial updates supported).
        body (PatchedServicePhotoUpdateRequest | Unset): Serializer for updating service photos
            (partial updates supported).
        body (PatchedServicePhotoUpdateRequest | Unset): Serializer for updating service photos
            (partial updates supported).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        photo_id=photo_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    photo_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        PatchedServicePhotoUpdateRequest
        | PatchedServicePhotoUpdateRequest
        | PatchedServicePhotoUpdateRequest
        | Unset
    ) = UNSET,
) -> APIResponse | None:
    """Update service photo

     Update photo metadata (caption, order).

    Args:
        photo_id (UUID):
        body (PatchedServicePhotoUpdateRequest | Unset): Serializer for updating service photos
            (partial updates supported).
        body (PatchedServicePhotoUpdateRequest | Unset): Serializer for updating service photos
            (partial updates supported).
        body (PatchedServicePhotoUpdateRequest | Unset): Serializer for updating service photos
            (partial updates supported).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return sync_detailed(
        photo_id=photo_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    photo_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        PatchedServicePhotoUpdateRequest
        | PatchedServicePhotoUpdateRequest
        | PatchedServicePhotoUpdateRequest
        | Unset
    ) = UNSET,
) -> Response[APIResponse]:
    """Update service photo

     Update photo metadata (caption, order).

    Args:
        photo_id (UUID):
        body (PatchedServicePhotoUpdateRequest | Unset): Serializer for updating service photos
            (partial updates supported).
        body (PatchedServicePhotoUpdateRequest | Unset): Serializer for updating service photos
            (partial updates supported).
        body (PatchedServicePhotoUpdateRequest | Unset): Serializer for updating service photos
            (partial updates supported).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        photo_id=photo_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    photo_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        PatchedServicePhotoUpdateRequest
        | PatchedServicePhotoUpdateRequest
        | PatchedServicePhotoUpdateRequest
        | Unset
    ) = UNSET,
) -> APIResponse | None:
    """Update service photo

     Update photo metadata (caption, order).

    Args:
        photo_id (UUID):
        body (PatchedServicePhotoUpdateRequest | Unset): Serializer for updating service photos
            (partial updates supported).
        body (PatchedServicePhotoUpdateRequest | Unset): Serializer for updating service photos
            (partial updates supported).
        body (PatchedServicePhotoUpdateRequest | Unset): Serializer for updating service photos
            (partial updates supported).

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return (
        await asyncio_detailed(
            photo_id=photo_id,
            client=client,
            body=body,
        )
    ).parsed
