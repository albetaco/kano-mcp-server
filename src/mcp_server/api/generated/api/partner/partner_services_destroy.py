from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.partner_services_destroy_response_204 import (
    PartnerServicesDestroyResponse204,
)
from ...models.partner_services_destroy_response_403 import (
    PartnerServicesDestroyResponse403,
)
from ...models.partner_services_destroy_response_404 import (
    PartnerServicesDestroyResponse404,
)
from ...types import Response


def _get_kwargs(
    service_id: UUID,
) -> dict[str, Any]:
    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/api/v1/mobile/partner/services/{service_id}/".format(
            service_id=quote(str(service_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PartnerServicesDestroyResponse204
    | PartnerServicesDestroyResponse403
    | PartnerServicesDestroyResponse404
    | None
):
    if response.status_code == 204:
        response_204 = PartnerServicesDestroyResponse204.from_dict(response.json())

        return response_204

    if response.status_code == 403:
        response_403 = PartnerServicesDestroyResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = PartnerServicesDestroyResponse404.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    PartnerServicesDestroyResponse204
    | PartnerServicesDestroyResponse403
    | PartnerServicesDestroyResponse404
]:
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
) -> Response[
    PartnerServicesDestroyResponse204
    | PartnerServicesDestroyResponse403
    | PartnerServicesDestroyResponse404
]:
    """Delete partner service

     Delete a partner service.

    Args:
        service_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PartnerServicesDestroyResponse204 | PartnerServicesDestroyResponse403 | PartnerServicesDestroyResponse404]
    """

    kwargs = _get_kwargs(
        service_id=service_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    service_id: UUID,
    *,
    client: AuthenticatedClient,
) -> (
    PartnerServicesDestroyResponse204
    | PartnerServicesDestroyResponse403
    | PartnerServicesDestroyResponse404
    | None
):
    """Delete partner service

     Delete a partner service.

    Args:
        service_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PartnerServicesDestroyResponse204 | PartnerServicesDestroyResponse403 | PartnerServicesDestroyResponse404
    """

    return sync_detailed(
        service_id=service_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    service_id: UUID,
    *,
    client: AuthenticatedClient,
) -> Response[
    PartnerServicesDestroyResponse204
    | PartnerServicesDestroyResponse403
    | PartnerServicesDestroyResponse404
]:
    """Delete partner service

     Delete a partner service.

    Args:
        service_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PartnerServicesDestroyResponse204 | PartnerServicesDestroyResponse403 | PartnerServicesDestroyResponse404]
    """

    kwargs = _get_kwargs(
        service_id=service_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    service_id: UUID,
    *,
    client: AuthenticatedClient,
) -> (
    PartnerServicesDestroyResponse204
    | PartnerServicesDestroyResponse403
    | PartnerServicesDestroyResponse404
    | None
):
    """Delete partner service

     Delete a partner service.

    Args:
        service_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PartnerServicesDestroyResponse204 | PartnerServicesDestroyResponse403 | PartnerServicesDestroyResponse404
    """

    return (
        await asyncio_detailed(
            service_id=service_id,
            client=client,
        )
    ).parsed
