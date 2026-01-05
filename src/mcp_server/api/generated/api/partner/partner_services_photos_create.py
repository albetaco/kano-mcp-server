from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...models.service_photo_create_request import ServicePhotoCreateRequest
from ...types import UNSET, Response


def _get_kwargs(
    service_id: UUID,
    *,
    body: (
        ServicePhotoCreateRequest | ServicePhotoCreateRequest | ServicePhotoCreateRequest | Unset
    ) = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/partner/services/{service_id}/photos/".format(
            service_id=quote(str(service_id), safe=""),
        ),
    }

    if isinstance(body, ServicePhotoCreateRequest):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, ServicePhotoCreateRequest):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, ServicePhotoCreateRequest):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> APIResponse | None:
    if response.status_code == 201:
        response_201 = APIResponse.from_dict(response.json())

        return response_201

    if response.status_code == 400:
        response_400 = APIResponse.from_dict(response.json())

        return response_400

    if response.status_code == 403:
        response_403 = APIResponse.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = APIResponse.from_dict(response.json())

        return response_404

    if response.status_code == 413:
        response_413 = APIResponse.from_dict(response.json())

        return response_413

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
    service_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        ServicePhotoCreateRequest | ServicePhotoCreateRequest | ServicePhotoCreateRequest | Unset
    ) = UNSET,
) -> Response[APIResponse]:
    """Upload service photo

     Upload a new photo for a service. Accepts multipart/form-data.

    Args:
        service_id (UUID):
        body (ServicePhotoCreateRequest): Serializer for creating service photos.
        body (ServicePhotoCreateRequest): Serializer for creating service photos.
        body (ServicePhotoCreateRequest): Serializer for creating service photos.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        service_id=service_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    service_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        ServicePhotoCreateRequest | ServicePhotoCreateRequest | ServicePhotoCreateRequest | Unset
    ) = UNSET,
) -> APIResponse | None:
    """Upload service photo

     Upload a new photo for a service. Accepts multipart/form-data.

    Args:
        service_id (UUID):
        body (ServicePhotoCreateRequest): Serializer for creating service photos.
        body (ServicePhotoCreateRequest): Serializer for creating service photos.
        body (ServicePhotoCreateRequest): Serializer for creating service photos.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return sync_detailed(
        service_id=service_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    service_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        ServicePhotoCreateRequest | ServicePhotoCreateRequest | ServicePhotoCreateRequest | Unset
    ) = UNSET,
) -> Response[APIResponse]:
    """Upload service photo

     Upload a new photo for a service. Accepts multipart/form-data.

    Args:
        service_id (UUID):
        body (ServicePhotoCreateRequest): Serializer for creating service photos.
        body (ServicePhotoCreateRequest): Serializer for creating service photos.
        body (ServicePhotoCreateRequest): Serializer for creating service photos.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        service_id=service_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    service_id: UUID,
    *,
    client: AuthenticatedClient,
    body: (
        ServicePhotoCreateRequest | ServicePhotoCreateRequest | ServicePhotoCreateRequest | Unset
    ) = UNSET,
) -> APIResponse | None:
    """Upload service photo

     Upload a new photo for a service. Accepts multipart/form-data.

    Args:
        service_id (UUID):
        body (ServicePhotoCreateRequest): Serializer for creating service photos.
        body (ServicePhotoCreateRequest): Serializer for creating service photos.
        body (ServicePhotoCreateRequest): Serializer for creating service photos.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return (
        await asyncio_detailed(
            service_id=service_id,
            client=client,
            body=body,
        )
    ).parsed
