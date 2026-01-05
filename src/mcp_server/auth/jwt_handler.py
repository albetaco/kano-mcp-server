"""JWT token handling."""

import logging
from typing import Dict, Optional

import jwt
from pydantic import BaseModel

from mcp_server.config import settings

logger = logging.getLogger(__name__)


class TokenData(BaseModel):
    """Decoded JWT token data."""

    user_id: str
    email: Optional[str] = None
    exp: Optional[int] = None
    iat: Optional[int] = None


class JWTHandler:
    """JWT token handler for validation and decoding."""

    @staticmethod
    def extract_token_from_context(context: Dict) -> Optional[str]:
        """
        Extract JWT token from MCP context.

        Args:
            context: MCP context dictionary

        Returns:
            JWT token string or None
        """
        # MCP context may contain token in various places
        # Common patterns:
        # - context.get('token')
        # - context.get('access_token')
        # - context.get('auth', {}).get('token')
        # - Environment variable fallback

        token = (
            context.get("token")
            or context.get("access_token")
            or context.get("auth", {}).get("token")
        )

        if not token:
            # Fallback to environment variable
            import os

            token = os.getenv("KANOPARTY_ACCESS_TOKEN")

        return token

    @staticmethod
    def validate_token(token: str) -> TokenData:
        """
        Validate and decode JWT token.

        Args:
            token: JWT token string

        Returns:
            TokenData with decoded token information

        Raises:
            ValueError: If token is invalid or expired
        """
        try:
            # Decode token without verification (we rely on API for validation)
            # If we have a secret key, we can verify it
            decode_kwargs = {"options": {"verify_signature": False}}

            if settings.jwt_secret_key:
                decode_kwargs = {
                    "key": settings.jwt_secret_key,
                    "algorithms": ["HS256"],
                }

            decoded = jwt.decode(token, **decode_kwargs)

            # Extract user ID (Mobile API uses 'uuid' as user identifier)
            user_id = decoded.get("user_id") or decoded.get("sub") or decoded.get("uuid")

            if not user_id:
                raise ValueError("Token does not contain user identifier")

            return TokenData(
                user_id=str(user_id),
                email=decoded.get("email"),
                exp=decoded.get("exp"),
                iat=decoded.get("iat"),
            )

        except jwt.ExpiredSignatureError:
            raise ValueError("Token has expired")
        except jwt.InvalidTokenError as e:
            raise ValueError(f"Invalid token: {str(e)}")

    @staticmethod
    def is_token_expired(token: str) -> bool:
        """
        Check if token is expired without full validation.

        Args:
            token: JWT token string

        Returns:
            True if token is expired, False otherwise
        """
        try:
            decoded = jwt.decode(
                token, options={"verify_signature": False, "verify_exp": False}
            )
            exp = decoded.get("exp")
            if exp:
                import time

                return time.time() >= exp
            return False
        except Exception:
            return True

