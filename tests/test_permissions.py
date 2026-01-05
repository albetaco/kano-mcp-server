"""Tests for permissions module."""

import os
from unittest.mock import MagicMock

import pytest

from mcp_server.auth.permissions import UserRoles, _extract_token_from_context, extract_user_roles


class TestUserRoles:
    """Tests for UserRoles constants."""

    def test_role_constants(self):
        """Test role constant values."""
        assert UserRoles.ADMIN == "admin"
        assert UserRoles.MANAGER == "manager"
        assert UserRoles.PARTNER == "partner"
        assert UserRoles.CUSTOMER == "customer"


class TestExtractUserRoles:
    """Tests for extract_user_roles function."""

    def test_admin_role_from_is_staff(self):
        """Test admin role extraction from is_staff."""
        profile = {"roles": {"is_staff": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.ADMIN in roles

    def test_admin_role_from_is_superuser(self):
        """Test admin role extraction from is_superuser."""
        profile = {"roles": {"is_superuser": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.ADMIN in roles

    def test_admin_role_from_is_admin(self):
        """Test admin role extraction from is_admin."""
        profile = {"roles": {"is_admin": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.ADMIN in roles

    def test_manager_role(self):
        """Test manager role extraction."""
        profile = {"roles": {"is_manager": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.MANAGER in roles

    def test_partner_role(self):
        """Test partner role extraction."""
        profile = {"roles": {"is_partner": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.PARTNER in roles

    def test_multiple_roles(self):
        """Test multiple roles extraction."""
        profile = {"roles": {"is_staff": True, "is_manager": True, "is_partner": True}}
        roles = extract_user_roles(profile)
        assert UserRoles.ADMIN in roles
        assert UserRoles.MANAGER in roles
        assert UserRoles.PARTNER in roles

    def test_default_customer_role(self):
        """Test default customer role when no specific roles."""
        profile = {"roles": {}}
        roles = extract_user_roles(profile)
        assert roles == [UserRoles.CUSTOMER]

    def test_empty_profile(self):
        """Test customer role for empty profile."""
        profile = {}
        roles = extract_user_roles(profile)
        assert roles == [UserRoles.CUSTOMER]


class TestExtractTokenFromContext:
    """Tests for _extract_token_from_context function."""

    def test_token_from_context_state_access_token(self):
        """Test token extraction from context state with 'access_token' key."""
        ctx = MagicMock()
        ctx.get_state.side_effect = lambda key: "test_token_123" if key == "access_token" else None

        token = _extract_token_from_context(ctx)
        assert token == "test_token_123"

    def test_token_from_context_state_token(self):
        """Test token extraction from context state with 'token' key."""
        ctx = MagicMock()

        def get_state_mock(key):
            if key == "token":
                return "token_456"
            return None

        ctx.get_state.side_effect = get_state_mock

        token = _extract_token_from_context(ctx)
        assert token == "token_456"

    def test_token_from_context_state_auth_token(self):
        """Test token extraction from context state with 'auth_token' key."""
        ctx = MagicMock()

        def get_state_mock(key):
            if key == "auth_token":
                return "auth_token_789"
            return None

        ctx.get_state.side_effect = get_state_mock

        token = _extract_token_from_context(ctx)
        assert token == "auth_token_789"

    def test_token_from_request_headers(self):
        """Test token extraction from request headers in context."""
        ctx = MagicMock()

        def get_state_mock(key):
            if key == "request":
                return {"headers": {"authorization": "Bearer header_token_xyz"}}
            return None

        ctx.get_state.side_effect = get_state_mock

        token = _extract_token_from_context(ctx)
        assert token == "header_token_xyz"

    def test_token_from_environment(self, monkeypatch):
        """Test token extraction from environment variable."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "env_token_abc")
        ctx = MagicMock()
        ctx.get_state.return_value = None

        token = _extract_token_from_context(ctx)
        assert token == "env_token_abc"

    def test_no_context_uses_environment(self, monkeypatch):
        """Test token extraction with no context falls back to environment."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "fallback_token")

        token = _extract_token_from_context(None)
        assert token == "fallback_token"

    def test_no_token_available(self, monkeypatch):
        """Test None returned when no token available."""
        monkeypatch.delenv("KANOPARTY_ACCESS_TOKEN", raising=False)
        ctx = MagicMock()
        ctx.get_state.return_value = None

        token = _extract_token_from_context(ctx)
        assert token is None

    def test_bearer_prefix_case_insensitive(self):
        """Test Bearer prefix is handled case-insensitively."""
        ctx = MagicMock()

        def get_state_mock(key):
            if key == "request":
                return {"headers": {"authorization": "BEARER uppercase_token"}}
            return None

        ctx.get_state.side_effect = get_state_mock

        token = _extract_token_from_context(ctx)
        assert token == "uppercase_token"

    def test_priority_context_state_over_environment(self, monkeypatch):
        """Test context state takes priority over environment variable."""
        monkeypatch.setenv("KANOPARTY_ACCESS_TOKEN", "env_token")
        ctx = MagicMock()
        ctx.get_state.side_effect = lambda key: "context_token" if key == "access_token" else None

        token = _extract_token_from_context(ctx)
        assert token == "context_token"
