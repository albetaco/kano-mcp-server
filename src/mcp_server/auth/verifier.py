"""Bearer token verification for the hosted server."""

import logging
from typing import Optional

from fastmcp.server.auth import AccessToken, TokenVerifier

from mcp_server.api.client import AuthenticationError, BaseAPIClient
from mcp_server.api.client import PermissionError as APIPermissionError
from mcp_server.auth.permissions import extract_user_roles, get_user_profile

logger = logging.getLogger(__name__)


class MobileAPITokenVerifier(TokenVerifier):
    """
    Verify a bearer token by asking the Mobile API who it belongs to.

    The Mobile API is the only party that can say whether a token is valid:
    it issues the tokens and can revoke them. This server holds no signing
    key and decides nothing from the token's contents.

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
            API does not accept the token

        Raises:
            APIError: If the Mobile API cannot be reached or fails. A caller
                with a good token must not be told that the token is bad.
        """
        if not token:
            return None

        api_client = BaseAPIClient(access_token=token)
        try:
            profile = await get_user_profile(api_client)
        except (AuthenticationError, APIPermissionError):
            logger.info("Mobile API did not accept the bearer token")
            return None
        finally:
            await api_client.close()

        user_id = (profile.get("user") or {}).get("id") or profile.get("id")
        return AccessToken(
            token=token,
            client_id=str(user_id) if user_id is not None else "unknown",
            scopes=extract_user_roles(profile),
            claims={"profile": profile},
        )
