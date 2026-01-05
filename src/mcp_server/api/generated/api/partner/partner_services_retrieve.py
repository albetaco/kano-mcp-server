from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.partner_services_retrieve_response_200 import (
    PartnerServicesRetrieveResponse200,
)
from ...models.partner_services_retrieve_response_403 import (
    PartnerServicesRetrieveResponse403,
)
from ...types import Response


def _get_kwargs() -> dict[str, Any]:
    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/mobile/partner/services/",
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> PartnerServicesRetrieveResponse200 | PartnerServicesRetrieveResponse403 | None:
    if response.status_code == 200:
        response_200 = PartnerServicesRetrieveResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 403:
        response_403 = PartnerServicesRetrieveResponse403.from_dict(response.json())

        return response_403

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[PartnerServicesRetrieveResponse200 | PartnerServicesRetrieveResponse403]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
) -> Response[PartnerServicesRetrieveResponse200 | PartnerServicesRetrieveResponse403]:
    """List partner services

     List all services for the authenticated partner.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PartnerServicesRetrieveResponse200 | PartnerServicesRetrieveResponse403]
    """

    kwargs = _get_kwargs()

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
) -> PartnerServicesRetrieveResponse200 | PartnerServicesRetrieveResponse403 | None:
    """List partner services

     List all services for the authenticated partner.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PartnerServicesRetrieveResponse200 | PartnerServicesRetrieveResponse403
    """

    return sync_detailed(
        client=client,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
) -> Response[PartnerServicesRetrieveResponse200 | PartnerServicesRetrieveResponse403]:
    """List partner services

     List all services for the authenticated partner.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PartnerServicesRetrieveResponse200 | PartnerServicesRetrieveResponse403]
    """

    kwargs = _get_kwargs()

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
) -> PartnerServicesRetrieveResponse200 | PartnerServicesRetrieveResponse403 | None:
    """List partner services

     List all services for the authenticated partner.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PartnerServicesRetrieveResponse200 | PartnerServicesRetrieveResponse403
    """

    return (
        await asyncio_detailed(
            client=client,
        )
    ).parsed
