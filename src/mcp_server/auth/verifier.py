"""Bearer token verification for the hosted server."""

import hashlib
import logging
from typing import Optional

from fastmcp.server.auth import AccessToken, TokenVerifier

from mcp_server.api.client import APIError, AuthenticationError, BaseAPIClient, InvalidRequestError
from mcp_server.api.client import PermissionError as APIPermissionError
from mcp_server.auth.permissions import extract_user_roles, get_user_profile
from mcp_server.config import settings
from mcp_server.utils.cache import cache_key, get_profile_cache

logger = logging.getLogger(__name__)


# Service tokens start with this. They are not OAuth tokens and are never exchanged.
SERVICE_TOKEN_PREFIX = "kpst_"
# Stop using an exchanged token this many seconds before it expires.
EXCHANGE_EXPIRY_MARGIN_SECONDS = 30


class MobileAPITokenVerifier(TokenVerifier):
    """
    Verify a bearer token by asking the Mobile API who it belongs to.

    The Mobile API is the only party that can say whether a token is valid:
    it issues the tokens and can revoke them. This server holds no signing
    key and decides nothing from the token's contents.

    A caller sends one of two kinds of token:

    - A service token. It is checked as it is.
    - An OAuth access token that the authorization server issued for this
      server. It is first exchanged for a short-lived Mobile API token of the
      same user. The client's token is never sent to the Mobile API, and the
      tool call that follows uses the exchanged token.

    The profile fetched here is cached, so the tool call that follows reuses
    it instead of asking again.
    """

    async def verify_token(self, token: str) -> Optional[AccessToken]:
        """
        Verify a bearer token.

        Args:
            token: The bearer token from the Authorization header

        Returns:
            AccessToken with the user's id and roles, or None when the Mobile
            API answers 401 for the token. Its token attribute is the token
            to use for the Mobile API, which for an OAuth caller is the
            exchanged one.

        Raises:
            APIError: If the Mobile API cannot be reached, fails, or answers
                403. A caller with a good token must not be told that the
                token is bad.
        """
        if not token:
            return None

        api_token = token
        if settings.exchange_token and not token.startswith(SERVICE_TOKEN_PREFIX):
            # A token the exchange does not know may still be a Mobile API
            # token that a staff user pasted, so the profile check decides.
            api_token = await self._exchange(token) or token

        api_client = BaseAPIClient(access_token=api_token)
        try:
            profile = await get_user_profile(api_client)
        except AuthenticationError:
            logger.info("Mobile API did not accept the bearer token")
            return None
        except APIPermissionError as error:
            # The profile endpoint answers a bad token with 401 and never
            # with 403. A 403 comes from something between this server and
            # the API, such as a firewall rule. It is raised as a fault so
            # that it is counted as a server error and nobody is told that a
            # good token is bad.
            logger.error("Profile check was refused with 403: %s", error)
            raise APIError(
                "The Mobile API refused the profile check with 403. "
                "Something between this server and the API blocks the request."
            ) from error
        finally:
            await api_client.close()

        user_id = (profile.get("user") or {}).get("id") or profile.get("id")
        return AccessToken(
            token=api_token,
            client_id=str(user_id) if user_id is not None else "unknown",
            scopes=extract_user_roles(profile),
            claims={"profile": profile},
        )

    async def _exchange(self, token: str) -> Optional[str]:
        """
        Exchange an OAuth access token for a Mobile API token of the same user.

        The request carries this server's own credential and the address the
        token must be bound to. The credential alone gets nothing: the
        exchange needs the user's token.

        Returns:
            The Mobile API token, or None when the exchange does not accept
            the user's token

        Raises:
            APIError: If the exchange refuses this server's own credential or
                cannot be reached. Both are faults of the deployment.
        """
        key = cache_key("exchange", hashlib.sha256(token.encode()).hexdigest())
        cached = await get_profile_cache().get(key)
        if cached is not None:
            return cached

        api_client = BaseAPIClient(access_token=settings.exchange_token)
        try:
            response = await api_client.post(
                "/auth/mcp/exchange/",
                data={"subject_token": token, "resource": settings.resource_url},
            )
        except InvalidRequestError:
            return None
        except (AuthenticationError, APIPermissionError) as error:
            logger.error("Token exchange refused this server's credential: %s", error)
            raise APIError("The token exchange refused this server's own credential.") from error
        finally:
            await api_client.close()

        api_token = response.data["access_token"]
        lifetime = int(response.data.get("expires_in", 0)) - EXCHANGE_EXPIRY_MARGIN_SECONDS
        if lifetime > 0:
            await get_profile_cache().set(key, api_token, lifetime)
        return api_token
