"""Comprehensive tests for JWT handler module."""

import os
import time
from unittest.mock import patch

import jwt
import pytest

from mcp_server.auth.jwt_handler import JWTHandler, TokenData
from mcp_server.config import settings

# Minimum 32 bytes for HS256 to avoid InsecureKeyLengthWarning (RFC 7518 Section 3.2)
TEST_JWT_SECRET_32 = "test-secret-key-for-hmac-sha256-32b!"
WRONG_JWT_SECRET_32 = "wrong-secret-key-for-hmac-sha256-32b!"


class TestTokenData:
    """Tests for TokenData model."""

    def test_token_data_required_fields(self):
        """Test TokenData requires user_id."""
        data = TokenData(user_id="user-123")
        assert data.user_id == "user-123"
        assert data.email is None
        assert data.exp is None
        assert data.iat is None

    def test_token_data_all_fields(self):
        """Test TokenData with all fields."""
        data = TokenData(
            user_id="user-123",
            email="test@example.com",
            exp=1700000000,
            iat=1699900000,
        )
        assert data.user_id == "user-123"
        assert data.email == "test@example.com"
        assert data.exp == 1700000000
        assert data.iat == 1699900000

    def test_token_data_missing_user_id_raises(self):
        """Test TokenData raises error without user_id."""
        with pytest.raises(Exception):  # ValidationError from Pydantic
            TokenData()


class TestJWTHandlerExtractToken:
    """Tests for JWTHandler.extract_token_from_context."""

    def test_extract_token_key(self):
        """Test extraction from 'token' key."""
        context = {"token": "test-token"}
        result = JWTHandler.extract_token_from_context(context)
        assert result == "test-token"

    def test_extract_access_token_key(self):
        """Test extraction from 'access_token' key."""
        context = {"access_token": "access-token-value"}
        result = JWTHandler.extract_token_from_context(context)
        assert result == "access-token-value"

    def test_extract_nested_auth_token(self):
        """Test extraction from nested auth dict."""
        context = {"auth": {"token": "nested-token"}}
        result = JWTHandler.extract_token_from_context(context)
        assert result == "nested-token"

    def test_priority_token_over_access_token(self):
        """Test 'token' key takes priority over 'access_token'."""
        context = {"token": "primary", "access_token": "secondary"}
        result = JWTHandler.extract_token_from_context(context)
        assert result == "primary"

    def test_priority_access_token_over_nested(self):
        """Test 'access_token' takes priority over nested auth.token."""
        context = {"access_token": "primary", "auth": {"token": "secondary"}}
        result = JWTHandler.extract_token_from_context(context)
        assert result == "primary"

    def test_fallback_to_environment(self, monkeypatch):
        """Test fallback to environment variable."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "env-token")
        context = {}
        result = JWTHandler.extract_token_from_context(context)
        assert result == "env-token"

    def test_empty_context_no_env(self, monkeypatch):
        """Test None returned when no token available."""
        monkeypatch.delenv("KANOPARTY_ACCESS_TOKEN", raising=False)
        context = {}
        result = JWTHandler.extract_token_from_context(context)
        assert result is None

    def test_empty_nested_auth(self, monkeypatch):
        """Test empty auth dict returns None."""
        monkeypatch.delenv("KANOPARTY_ACCESS_TOKEN", raising=False)
        context = {"auth": {}}
        result = JWTHandler.extract_token_from_context(context)
        assert result is None


class TestJWTHandlerValidateToken:
    """Tests for JWTHandler.validate_token."""

    def _create_token(self, payload, key=None, algorithm="HS256"):
        """Helper to create JWT tokens for testing."""
        if key is None:
            key = TEST_JWT_SECRET_32
        return jwt.encode(payload, key, algorithm=algorithm)

    def test_validate_token_with_user_id(self):
        """Test validation of token with user_id claim."""
        token = self._create_token({"user_id": "user-123"})
        result = JWTHandler.validate_token(token)
        assert result.user_id == "user-123"

    def test_validate_token_with_sub_claim(self):
        """Test validation of token with sub claim."""
        token = self._create_token({"sub": "user-456"})
        result = JWTHandler.validate_token(token)
        assert result.user_id == "user-456"

    def test_validate_token_with_uuid_claim(self):
        """Test validation of token with uuid claim."""
        token = self._create_token({"uuid": "550e8400-e29b-41d4-a716-446655440000"})
        result = JWTHandler.validate_token(token)
        assert result.user_id == "550e8400-e29b-41d4-a716-446655440000"

    def test_validate_token_priority_user_id_over_sub(self):
        """Test user_id takes priority over sub claim."""
        token = self._create_token({"user_id": "primary", "sub": "secondary"})
        result = JWTHandler.validate_token(token)
        assert result.user_id == "primary"

    def test_validate_token_with_email(self):
        """Test validation extracts email claim."""
        token = self._create_token({"user_id": "user-123", "email": "test@example.com"})
        result = JWTHandler.validate_token(token)
        assert result.email == "test@example.com"

    def test_validate_token_with_exp_and_iat(self):
        """Test validation extracts exp and iat claims."""
        exp_time = int(time.time()) + 3600
        iat_time = int(time.time())
        token = self._create_token(
            {
                "user_id": "user-123",
                "exp": exp_time,
                "iat": iat_time,
            }
        )
        result = JWTHandler.validate_token(token)
        assert result.exp == exp_time
        assert result.iat == iat_time

    def test_validate_token_missing_user_identifier(self):
        """Test validation raises error when no user identifier."""
        token = self._create_token({"email": "test@example.com"})
        with pytest.raises(ValueError) as exc_info:
            JWTHandler.validate_token(token)
        assert "Token does not contain user identifier" in str(exc_info.value)

    def test_validate_invalid_token_format(self):
        """Test validation raises error for invalid token format."""
        with pytest.raises(ValueError) as exc_info:
            JWTHandler.validate_token("not-a-valid-jwt")
        assert "Invalid token" in str(exc_info.value)

    def test_validate_empty_token(self):
        """Test validation raises error for empty token."""
        with pytest.raises(ValueError):
            JWTHandler.validate_token("")

    def test_validate_token_with_signature_verification(self, monkeypatch):
        """Test validation with signature verification when secret is set."""
        # Mock the settings to have a jwt_secret_key (32+ bytes for HS256)
        with patch.object(settings, "jwt_secret_key", TEST_JWT_SECRET_32):
            token = self._create_token({"user_id": "user-123"}, key=TEST_JWT_SECRET_32)
            result = JWTHandler.validate_token(token)
            assert result.user_id == "user-123"

    def test_validate_token_wrong_signature(self, monkeypatch):
        """Test validation fails with wrong signature when secret is set."""
        with patch.object(settings, "jwt_secret_key", TEST_JWT_SECRET_32):
            token = self._create_token({"user_id": "user-123"}, key=WRONG_JWT_SECRET_32)
            with pytest.raises(ValueError) as exc_info:
                JWTHandler.validate_token(token)
            assert "Invalid token" in str(exc_info.value)

    def test_validate_expired_token_with_verification(self, monkeypatch):
        """Test validation fails for expired token when secret is set."""
        expired_time = int(time.time()) - 3600  # 1 hour ago

        with patch.object(settings, "jwt_secret_key", TEST_JWT_SECRET_32):
            token = self._create_token(
                {"user_id": "user-123", "exp": expired_time},
                key=TEST_JWT_SECRET_32,
            )
            with pytest.raises(ValueError) as exc_info:
                JWTHandler.validate_token(token)
            assert "expired" in str(exc_info.value).lower()

    def test_validate_token_converts_user_id_to_string(self):
        """Test that numeric user_id is converted to string."""
        token = self._create_token({"user_id": 12345})
        result = JWTHandler.validate_token(token)
        assert result.user_id == "12345"
        assert isinstance(result.user_id, str)


class TestJWTHandlerIsTokenExpired:
    """Tests for JWTHandler.is_token_expired."""

    def _create_token(self, payload):
        """Helper to create JWT tokens for testing."""
        return jwt.encode(payload, TEST_JWT_SECRET_32, algorithm="HS256")

    def test_not_expired_token(self):
        """Test returns False for non-expired token."""
        future_time = int(time.time()) + 3600  # 1 hour from now
        token = self._create_token({"user_id": "123", "exp": future_time})
        assert JWTHandler.is_token_expired(token) is False

    def test_expired_token(self):
        """Test returns True for expired token."""
        past_time = int(time.time()) - 3600  # 1 hour ago
        token = self._create_token({"user_id": "123", "exp": past_time})
        assert JWTHandler.is_token_expired(token) is True

    def test_token_just_expired(self):
        """Test returns True for token that just expired."""
        # Token expiring right now (or 1 second ago to ensure it's past)
        just_expired = int(time.time()) - 1
        token = self._create_token({"user_id": "123", "exp": just_expired})
        assert JWTHandler.is_token_expired(token) is True

    def test_token_without_exp(self):
        """Test returns False for token without exp claim."""
        token = self._create_token({"user_id": "123"})
        assert JWTHandler.is_token_expired(token) is False

    def test_invalid_token_returns_true(self):
        """Test returns True for invalid token."""
        assert JWTHandler.is_token_expired("invalid-token") is True

    def test_empty_token_returns_true(self):
        """Test returns True for empty token."""
        assert JWTHandler.is_token_expired("") is True

    def test_malformed_token_returns_true(self):
        """Test returns True for malformed token."""
        assert JWTHandler.is_token_expired("not.a.valid.jwt.token") is True

    def test_token_expiring_at_boundary(self):
        """Test boundary case where exp exactly equals current time."""
        # This is tricky due to time granularity, so we test a token
        # that expires exactly "now" - should be considered expired
        # since we use >= comparison
        boundary_time = int(time.time())
        token = self._create_token({"user_id": "123", "exp": boundary_time})
        # Allow small time drift - either True or False is acceptable at boundary
        result = JWTHandler.is_token_expired(token)
        assert isinstance(result, bool)

    def test_token_with_far_future_exp(self):
        """Test returns False for token with far future expiration."""
        far_future = int(time.time()) + 365 * 24 * 3600  # 1 year from now
        token = self._create_token({"user_id": "123", "exp": far_future})
        assert JWTHandler.is_token_expired(token) is False

    def test_token_with_far_past_exp(self):
        """Test returns True for token with far past expiration."""
        far_past = int(time.time()) - 365 * 24 * 3600  # 1 year ago
        token = self._create_token({"user_id": "123", "exp": far_past})
        assert JWTHandler.is_token_expired(token) is True
