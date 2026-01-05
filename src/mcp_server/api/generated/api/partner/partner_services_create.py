from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.partner_services_create_response_201 import (
    PartnerServicesCreateResponse201,
)
from ...models.partner_services_create_response_400 import (
    PartnerServicesCreateResponse400,
)
from ...models.partner_services_create_response_403 import (
    PartnerServicesCreateResponse403,
)
from ...models.service_create_update_request import ServiceCreateUpdateRequest
from ...types import UNSET, Response


def _get_kwargs(
    *,
    body: ServiceCreateUpdateRequest
    | ServiceCreateUpdateRequest
    | ServiceCreateUpdateRequest
    | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/partner/services/",
    }

    if isinstance(body, ServiceCreateUpdateRequest):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, ServiceCreateUpdateRequest):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, ServiceCreateUpdateRequest):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PartnerServicesCreateResponse201
    | PartnerServicesCreateResponse400
    | PartnerServicesCreateResponse403
    | None
):
    if response.status_code == 201:
        response_201 = PartnerServicesCreateResponse201.from_dict(response.json())

        return response_201

    if response.status_code == 400:
        response_400 = PartnerServicesCreateResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 403:
        response_403 = PartnerServicesCreateResponse403.from_dict(response.json())

        return response_403

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    PartnerServicesCreateResponse201
    | PartnerServicesCreateResponse400
    | PartnerServicesCreateResponse403
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: ServiceCreateUpdateRequest
    | ServiceCreateUpdateRequest
    | ServiceCreateUpdateRequest
    | Unset = UNSET,
) -> Response[
    PartnerServicesCreateResponse201
    | PartnerServicesCreateResponse400
    | PartnerServicesCreateResponse403
]:
    """Create partner service

     Create a new service for the authenticated partner.

    Args:
        body (ServiceCreateUpdateRequest): Serializer for creating/updating Service objects.
        body (ServiceCreateUpdateRequest): Serializer for creating/updating Service objects.
        body (ServiceCreateUpdateRequest): Serializer for creating/updating Service objects.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PartnerServicesCreateResponse201 | PartnerServicesCreateResponse400 | PartnerServicesCreateResponse403]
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
    body: ServiceCreateUpdateRequest
    | ServiceCreateUpdateRequest
    | ServiceCreateUpdateRequest
    | Unset = UNSET,
) -> (
    PartnerServicesCreateResponse201
    | PartnerServicesCreateResponse400
    | PartnerServicesCreateResponse403
    | None
):
    """Create partner service

     Create a new service for the authenticated partner.

    Args:
        body (ServiceCreateUpdateRequest): Serializer for creating/updating Service objects.
        body (ServiceCreateUpdateRequest): Serializer for creating/updating Service objects.
        body (ServiceCreateUpdateRequest): Serializer for creating/updating Service objects.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PartnerServicesCreateResponse201 | PartnerServicesCreateResponse400 | PartnerServicesCreateResponse403
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: ServiceCreateUpdateRequest
    | ServiceCreateUpdateRequest
    | ServiceCreateUpdateRequest
    | Unset = UNSET,
) -> Response[
    PartnerServicesCreateResponse201
    | PartnerServicesCreateResponse400
    | PartnerServicesCreateResponse403
]:
    """Create partner service

     Create a new service for the authenticated partner.

    Args:
        body (ServiceCreateUpdateRequest): Serializer for creating/updating Service objects.
        body (ServiceCreateUpdateRequest): Serializer for creating/updating Service objects.
        body (ServiceCreateUpdateRequest): Serializer for creating/updating Service objects.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PartnerServicesCreateResponse201 | PartnerServicesCreateResponse400 | PartnerServicesCreateResponse403]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: ServiceCreateUpdateRequest
    | ServiceCreateUpdateRequest
    | ServiceCreateUpdateRequest
    | Unset = UNSET,
) -> (
    PartnerServicesCreateResponse201
    | PartnerServicesCreateResponse400
    | PartnerServicesCreateResponse403
    | None
):
    """Create partner service

     Create a new service for the authenticated partner.

    Args:
        body (ServiceCreateUpdateRequest): Serializer for creating/updating Service objects.
        body (ServiceCreateUpdateRequest): Serializer for creating/updating Service objects.
        body (ServiceCreateUpdateRequest): Serializer for creating/updating Service objects.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PartnerServicesCreateResponse201 | PartnerServicesCreateResponse400 | PartnerServicesCreateResponse403
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
