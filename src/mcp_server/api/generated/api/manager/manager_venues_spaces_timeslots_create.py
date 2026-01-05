from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.api_response import APIResponse
from ...models.timeslot_request import TimeslotRequest
from ...types import UNSET, Response


def _get_kwargs(
    venue_slug: str,
    space_slug: str,
    *,
    body: list[TimeslotRequest]
    | list[TimeslotRequest]
    | list[TimeslotRequest]
    | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/mobile/manager/venues/{venue_slug}/spaces/{space_slug}/timeslots/".format(
            venue_slug=quote(str(venue_slug), safe=""),
            space_slug=quote(str(space_slug), safe=""),
        ),
    }

    if isinstance(body, list[TimeslotRequest]):
        _kwargs["json"] = []
        for body_item_data in body:
            body_item = body_item_data.to_dict()
            _kwargs["json"].append(body_item)

        headers["Content-Type"] = "application/json"
    if isinstance(body, list[TimeslotRequest]):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, list[TimeslotRequest]):
        headers["Content-Type"] = "multipart/form-data"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> APIResponse | None:
    if response.status_code == 400:
        response_400 = APIResponse.from_dict(response.json())

        return response_400

    if response.status_code == 403:
        response_403 = APIResponse.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = APIResponse.from_dict(response.json())

        return response_404

    if response.status_code == 501:
        response_501 = APIResponse.from_dict(response.json())

        return response_501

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
    space_slug: str,
    *,
    client: AuthenticatedClient,
    body: list[TimeslotRequest]
    | list[TimeslotRequest]
    | list[TimeslotRequest]
    | Unset = UNSET,
) -> Response[APIResponse]:
    """Update space timeslots

     Update timeslots for a space. Replaces all existing timeslots. Request body should be a JSON array
    of timeslot objects.

    Args:
        venue_slug (str):
        space_slug (str):
        body (list[TimeslotRequest]):
        body (list[TimeslotRequest]):
        body (list[TimeslotRequest]):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        venue_slug=venue_slug,
        space_slug=space_slug,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    venue_slug: str,
    space_slug: str,
    *,
    client: AuthenticatedClient,
    body: list[TimeslotRequest]
    | list[TimeslotRequest]
    | list[TimeslotRequest]
    | Unset = UNSET,
) -> APIResponse | None:
    """Update space timeslots

     Update timeslots for a space. Replaces all existing timeslots. Request body should be a JSON array
    of timeslot objects.

    Args:
        venue_slug (str):
        space_slug (str):
        body (list[TimeslotRequest]):
        body (list[TimeslotRequest]):
        body (list[TimeslotRequest]):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return sync_detailed(
        venue_slug=venue_slug,
        space_slug=space_slug,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    venue_slug: str,
    space_slug: str,
    *,
    client: AuthenticatedClient,
    body: list[TimeslotRequest]
    | list[TimeslotRequest]
    | list[TimeslotRequest]
    | Unset = UNSET,
) -> Response[APIResponse]:
    """Update space timeslots

     Update timeslots for a space. Replaces all existing timeslots. Request body should be a JSON array
    of timeslot objects.

    Args:
        venue_slug (str):
        space_slug (str):
        body (list[TimeslotRequest]):
        body (list[TimeslotRequest]):
        body (list[TimeslotRequest]):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[APIResponse]
    """

    kwargs = _get_kwargs(
        venue_slug=venue_slug,
        space_slug=space_slug,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    venue_slug: str,
    space_slug: str,
    *,
    client: AuthenticatedClient,
    body: list[TimeslotRequest]
    | list[TimeslotRequest]
    | list[TimeslotRequest]
    | Unset = UNSET,
) -> APIResponse | None:
    """Update space timeslots

     Update timeslots for a space. Replaces all existing timeslots. Request body should be a JSON array
    of timeslot objects.

    Args:
        venue_slug (str):
        space_slug (str):
        body (list[TimeslotRequest]):
        body (list[TimeslotRequest]):
        body (list[TimeslotRequest]):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        APIResponse
    """

    return (
        await asyncio_detailed(
            venue_slug=venue_slug,
            space_slug=space_slug,
            client=client,
            body=body,
        )
    ).parsed
