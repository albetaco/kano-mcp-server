"""Tests for authentication and authorization."""

from unittest.mock import patch

import pytest

from mcp_server.auth.jwt_handler import JWTHandler, TokenData
from mcp_server.auth.permissions import extract_user_roles, get_user_profile


def test_extract_token_from_context():
    """Test token extraction from context."""
    context = {"token": "test-token-123"}
    token = JWTHandler.extract_token_from_context(context)
    assert token == "test-token-123"


def test_extract_token_from_context_access_token():
    """Test token extraction using access_token key."""
    context = {"access_token": "test-token-456"}
    token = JWTHandler.extract_token_from_context(context)
    assert token == "test-token-456"


def test_extract_token_from_context_nested():
    """Test token extraction from nested auth dict."""
    context = {"auth": {"token": "test-token-789"}}
    token = JWTHandler.extract_token_from_context(context)
    assert token == "test-token-789"


def test_extract_user_roles_manager():
    """Test role extraction for manager."""
    profile = {
        "roles": {
            "is_manager": True,
            "is_partner": False,
            "manager_venues": ["venue-1", "venue-2"],
        }
    }
    roles = extract_user_roles(profile)
    assert "manager" in roles


def test_extract_user_roles_partner():
    """Test role extraction for partner."""
    profile = {
        "roles": {
            "is_manager": False,
            "is_partner": True,
            "partner_slug": "partner-1",
        }
    }
    roles = extract_user_roles(profile)
    assert "partner" in roles


def test_extract_user_roles_customer():
    """Test role extraction for customer (default)."""
    profile = {
        "roles": {
            "is_manager": False,
            "is_partner": False,
        }
    }
    roles = extract_user_roles(profile)
    assert "customer" in roles

