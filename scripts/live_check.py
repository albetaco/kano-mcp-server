#!/usr/bin/env python3
"""
Sign in to a running MCP server as a user and call every customer tool.

Mocked tests cannot show that a tool and the Mobile API agree. This script
can: it signs in the way a real MCP client does, with the MCP reference
client doing discovery, registration, PKCE and the token requests, and then
calls the customer tools and prints what they answer.

The script plays the user's browser for the sign-in: it follows the authorize
address through the site's sign-up and password pages and presses Approve. Use
it against a local or test stack only, with a test user that has a password.

Example, with the MCP server on port 8080 and OAuth sign-in configured:

    LIVE_CHECK_PASSWORD=... python scripts/live_check.py \\
        --email parent@example.com --venue party-palace --date 2026-12-05

With --write the script also changes data: it sets the user's first name
and sends a cancellation request for the user's first upcoming booking.
"""

import argparse
import asyncio
import html
import os
import re
import sys
from urllib.parse import parse_qs, urljoin, urlparse

import httpx
from mcp import ClientSession
from mcp.client.auth import OAuthClientProvider, TokenStorage
from mcp.client.streamable_http import streamablehttp_client
from mcp.shared.auth import OAuthClientMetadata

CALLBACK = "http://localhost:3030/callback"
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


class MemoryStorage(TokenStorage):
    """Keeps the client registration and the tokens for one run."""

    def __init__(self):
        self.tokens = None
        self.client_info = None

    async def get_tokens(self):
        return self.tokens

    async def set_tokens(self, tokens):
        self.tokens = tokens

    async def get_client_info(self):
        return self.client_info

    async def set_client_info(self, client_info):
        self.client_info = client_info


def hidden_fields(page):
    """The hidden inputs of a form, which carry the CSRF token and the OAuth request."""
    fields = {}
    for tag in re.findall(r"<input[^>]*>", page):
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        if attrs.get("type") == "hidden" and "name" in attrs:
            fields[attrs["name"]] = html.unescape(attrs.get("value", ""))
    return fields


class Browser:
    """The user's side of the sign-in: the site's own pages, then Approve."""

    def __init__(self, email, password):
        self.email = email
        self.password = password
        self.authorize_url = None

    async def open(self, url):
        self.authorize_url = url

    async def approve(self):
        with httpx.Client(follow_redirects=False, timeout=30) as browser:
            response = browser.get(self.authorize_url)
            if response.status_code == 302:
                # Not signed in: the sign-up page takes the email, the
                # password page takes the password, and the site returns to
                # the approval page.
                sign_up = urljoin(self.authorize_url, response.headers["location"])
                page = browser.get(sign_up)
                response = browser.post(
                    sign_up, data={**hidden_fields(page.text), "email": self.email}
                )
                password_page = urljoin(sign_up, response.headers["location"])
                page = browser.get(password_page)
                response = browser.post(
                    password_page,
                    data={
                        **hidden_fields(page.text),
                        "email": self.email,
                        "password": self.password,
                    },
                )
                back = urljoin(password_page, response.headers["location"])
                response = browser.get(back)
            else:
                back = self.authorize_url
            if response.status_code != 200:
                raise SystemExit(f"The approval page answered {response.status_code}.")
            approved = browser.post(
                back, data={**hidden_fields(response.text), "allow": "Authorize"}
            )
            answer = parse_qs(urlparse(approved.headers.get("location", "")).query)
            if "code" not in answer:
                raise SystemExit(f"Approval gave no code: {approved.status_code} {answer}")
            return answer["code"][0], answer.get("state", [None])[0]


async def call(session, name, **arguments):
    """Call one tool and print its answer."""
    print(f"\n=== {name}({', '.join(f'{k}={v!r}' for k, v in arguments.items())})")
    result = await session.call_tool(name, arguments)
    text = "\n".join(part.text for part in result.content if hasattr(part, "text"))
    if result.isError:
        print("TOOL ERROR")
    print(text)
    return text


async def run(args):
    browser = Browser(args.email, args.password)
    storage = MemoryStorage()
    provider = OAuthClientProvider(
        server_url=args.mcp_url,
        client_metadata=OAuthClientMetadata(
            client_name="Live check",
            redirect_uris=[CALLBACK],
            grant_types=["authorization_code", "refresh_token"],
            response_types=["code"],
        ),
        storage=storage,
        redirect_handler=browser.open,
        callback_handler=browser.approve,
    )
    async with streamablehttp_client(args.mcp_url, auth=provider) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            names = sorted(tool.name for tool in (await session.list_tools()).tools)
            print(f"Signed in as {args.email}. {len(names)} tools: {', '.join(names)}")

            await call(session, "get_profile")
            if args.write:
                await call(session, "update_profile", first_name="Live", phone="not a phone")
                await call(session, "update_profile", first_name="Live")
                await call(session, "get_profile")
            await call(session, "list_venue_filters")
            await call(session, "customer_search_venues", query=args.query)
            if args.area:
                await call(session, "customer_search_venues", area=args.area, guests=10)
            await call(session, "customer_search_venues")
            await call(session, "customer_get_venue_details", venue_slug=args.venue)
            await call(session, "customer_get_venue_details", venue_slug="no-such-venue")
            await call(
                session,
                "check_venue_availability",
                venue_slug=args.venue,
                date=args.date,
                kids=10,
                adults=10,
            )
            await call(
                session, "check_venue_availability", venue_slug=args.venue, date="2020-01-01"
            )
            await call(
                session,
                "check_multiple_venues_availability",
                venue_slugs=[args.venue, *args.other_venues],
                date=args.date,
                kids=10,
                adults=10,
            )
            await call(session, "list_my_bookings")
            upcoming = await call(session, "list_my_bookings", when="upcoming")
            await call(session, "list_my_bookings", status="no-such-state")
            booking_ids = UUID.findall(upcoming)
            if booking_ids:
                booking_id = booking_ids[0]
                await call(session, "customer_get_booking_details", booking_id=booking_id)
                await call(
                    session,
                    "request_booking_cancellation",
                    booking_id=booking_id,
                    reason="Live check",
                )
                if args.write:
                    for _ in range(2):
                        await call(
                            session,
                            "request_booking_cancellation",
                            booking_id=booking_id,
                            reason="Live check",
                            confirm=True,
                        )
                    await call(session, "customer_get_booking_details", booking_id=booking_id)
            if args.other_booking:
                await call(session, "customer_get_booking_details", booking_id=args.other_booking)
                if args.write:
                    await call(
                        session,
                        "request_booking_cancellation",
                        booking_id=args.other_booking,
                        reason="Live check",
                        confirm=True,
                    )


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--mcp-url", default="http://localhost:8080/mcp")
    parser.add_argument("--email", required=True)
    parser.add_argument("--venue", required=True, help="Slug of a venue to read")
    parser.add_argument("--date", required=True, help="Date for availability, YYYY-MM-DD")
    parser.add_argument("--query", default="party", help="Text for the venue search")
    parser.add_argument("--area", help="Place name for a search by area")
    parser.add_argument("--other-venues", nargs="*", default=[], help="More slugs")
    parser.add_argument(
        "--other-booking", help="Id of a booking of another user. It must not be readable"
    )
    parser.add_argument(
        "--write",
        action="store_true",
        help="Also update the profile and send a cancellation request. Changes data",
    )
    args = parser.parse_args()
    args.password = os.environ.get("LIVE_CHECK_PASSWORD")
    if not args.password:
        sys.exit("Set LIVE_CHECK_PASSWORD to the test user's password.")
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
