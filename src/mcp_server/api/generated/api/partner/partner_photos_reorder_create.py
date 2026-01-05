from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...models.partner_photo_reorder_request import PartnerPhotoReorderRequest
from ...types import UNSET, Response


def _get_kwargs(
    *,
    body: (
        PartnerPhotoReorderRequest | PartnerPhotoReorderRequest | PartnerPhotoReorderRequest | Unset
    ) = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/partner/photos/reorder/",
    }

    if isinstance(body, PartnerPhotoReorderRequest):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, PartnerPhotoReorderRequest):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, PartnerPhotoReorderRequest):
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
    *,
    client: AuthenticatedClient,
    body: (
        PartnerPhotoReorderRequest | PartnerPhotoReorderRequest | PartnerPhotoReorderRequest | Unset
    ) = UNSET,
) -> Response[APIResponse]:
    """Reorder partner photos

     Reorder photos for the authenticated partner.

    Args:
        body (PartnerPhotoReorderRequest): Serializer for reordering partner photos.
        body (PartnerPhotoReorderRequest): Serializer for reordering partner photos.
        body (PartnerPhotoReorderRequest): Serializer for reordering partner photos.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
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
        PartnerPhotoReorderRequest | PartnerPhotoReorderRequest | PartnerPhotoReorderRequest | Unset
    ) = UNSET,
) -> APIResponse | None:
    """Reorder partner photos

     Reorder photos for the authenticated partner.

    Args:
        body (PartnerPhotoReorderRequest): Serializer for reordering partner photos.
        body (PartnerPhotoReorderRequest): Serializer for reordering partner photos.
        body (PartnerPhotoReorderRequest): Serializer for reordering partner photos.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: (
        PartnerPhotoReorderRequest | PartnerPhotoReorderRequest | PartnerPhotoReorderRequest | Unset
    ) = UNSET,
) -> Response[APIResponse]:
    """Reorder partner photos

     Reorder photos for the authenticated partner.

    Args:
        body (PartnerPhotoReorderRequest): Serializer for reordering partner photos.
        body (PartnerPhotoReorderRequest): Serializer for reordering partner photos.
        body (PartnerPhotoReorderRequest): Serializer for reordering partner photos.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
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
        PartnerPhotoReorderRequest | PartnerPhotoReorderRequest | PartnerPhotoReorderRequest | Unset
    ) = UNSET,
) -> APIResponse | None:
    """Reorder partner photos

     Reorder photos for the authenticated partner.

    Args:
        body (PartnerPhotoReorderRequest): Serializer for reordering partner photos.
        body (PartnerPhotoReorderRequest): Serializer for reordering partner photos.
        body (PartnerPhotoReorderRequest): Serializer for reordering partner photos.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
