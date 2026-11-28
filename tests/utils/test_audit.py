"""Tests for audit logging (PII-safe actor hint and structured events)."""

import logging
from unittest.mock import patch

from mcp_server.utils.audit import audit_log


class TestAuditLogActorRole:
    """Tests for actor role derivation (no PII in output)."""

    def test_actor_role_admin(self):
        """Admin/staff/superuser profiles resolve to 'admin'."""
        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(
                action="test",
                resource_type="x",
                user_profile={"roles": {"is_staff": True}},
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["actor_role"] == "admin"

        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(
                action="test",
                resource_type="x",
                user_profile={"roles": {"is_superuser": True}},
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["actor_role"] == "admin"

        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(
                action="test",
                resource_type="x",
                user_profile={"roles": {"is_admin": True}},
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["actor_role"] == "admin"

    def test_actor_role_manager(self):
        """Manager profile resolves to 'manager'."""
        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(
                action="test",
                resource_type="x",
                user_profile={"roles": {"is_manager": True}},
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["actor_role"] == "manager"

    def test_actor_role_partner(self):
        """Partner profile resolves to 'partner'."""
        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(
                action="test",
                resource_type="x",
                user_profile={"roles": {"is_partner": True}},
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["actor_role"] == "partner"

    def test_actor_role_customer(self):
        """Customer or empty roles resolve to 'customer'."""
        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(
                action="test",
                resource_type="x",
                user_profile={"roles": {"is_customer": True}},
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["actor_role"] == "customer"

        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(
                action="test",
                resource_type="x",
                user_profile={"roles": {}},
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["actor_role"] == "customer"

    def test_actor_role_fallback_hashed_user_id(self):
        """When roles exist but no role flags set, uses hashed user id (no PII)."""
        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            # roles present but no is_* flags -> fallback to hashed user id
            audit_log(
                action="test",
                resource_type="x",
                user_profile={
                    "id": "user-uuid-123",
                    "email": "secret@example.com",
                    "roles": {"is_customer": False},
                },
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["actor_role"].startswith("user:")
            assert "secret" not in payload["actor_role"]
            assert "example.com" not in payload["actor_role"]
            assert len(payload["actor_role"]) == len("user:") + 12

    def test_actor_role_unknown_when_no_profile(self):
        """None or missing user_profile yields 'unknown'."""
        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(action="test", resource_type="x", user_profile=None)
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["actor_role"] == "unknown"


class TestAuditLogPayload:
    """Tests for audit log payload structure and fields."""

    def test_payload_contains_required_fields(self):
        """Audit payload includes audit, action, resource_type, actor_role, outcome."""
        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(
                action="booking.status_change",
                resource_type="booking",
                user_profile={"roles": {"is_manager": True}},
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["audit"] is True
            assert payload["action"] == "booking.status_change"
            assert payload["resource_type"] == "booking"
            assert payload["actor_role"] == "manager"
            assert payload["outcome"] == "success"

    def test_payload_includes_resource_id_when_provided(self):
        """Optional resource_id is included when set."""
        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(
                action="quote.accept",
                resource_type="quote_request",
                resource_id="quote-uuid-456",
                user_profile=None,
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["resource_id"] == "quote-uuid-456"

    def test_payload_omits_resource_id_when_none(self):
        """resource_id is not in payload when None."""
        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(
                action="user.list",
                resource_type="user",
                user_profile=None,
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert "resource_id" not in payload

    def test_payload_includes_reason_capped(self):
        """Reason is included and capped at 500 chars."""
        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(
                action="quote.reject",
                resource_type="quote_request",
                reason="Short reason",
                user_profile=None,
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["reason"] == "Short reason"

        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            long_reason = "x" * 600
            audit_log(
                action="quote.reject",
                resource_type="quote_request",
                reason=long_reason,
                user_profile=None,
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert len(payload["reason"]) == 500

    def test_payload_includes_extra_context(self):
        """Extra kwargs are merged into payload (e.g. venue_slug)."""
        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(
                action="booking.create_quick",
                resource_type="booking",
                resource_id="booking-123",
                user_profile=None,
                venue_slug="my-venue",
                status="confirmed",
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["venue_slug"] == "my-venue"
            assert payload["status"] == "confirmed"

    def test_outcome_failure(self):
        """outcome can be 'failure'."""
        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(
                action="booking.cancel",
                resource_type="booking",
                outcome="failure",
                user_profile=None,
            )
            payload = mock_log.info.call_args[1]["extra"]
            assert payload["outcome"] == "failure"

    def test_logger_called_with_info(self):
        """Audit events are logged at INFO level."""
        with patch("mcp_server.utils.audit._AUDIT_LOGGER") as mock_log:
            audit_log(action="test", resource_type="x")
            mock_log.info.assert_called_once()
            assert mock_log.info.call_args[0][0].startswith("audit:")


class TestAuditActorId:
    """An audit entry names the caller by id, never by email or name."""

    def test_entry_carries_the_user_id(self, caplog):
        """The id from the caller's profile is logged as actor_id."""
        profile = {"user": {"id": "user-uuid-1", "email": "manager@example.com"}, "roles": {}}

        with caplog.at_level(logging.INFO, logger="mcp_server.audit"):
            audit_log("booking.cancel", "booking", user_profile=profile)

        record = caplog.records[-1]
        assert record.actor_id == "user-uuid-1"
        assert "manager@example.com" not in str(record.__dict__)

    def test_entry_carries_the_service_token_id(self, caplog):
        """A service token is named by its token id."""
        profile = {"user": {"id": "service-token:42"}, "roles": {"is_admin": True}}

        with caplog.at_level(logging.INFO, logger="mcp_server.audit"):
            audit_log("user.list", "user", user_profile=profile)

        assert caplog.records[-1].actor_id == "service-token:42"

    def test_entry_without_a_profile_has_no_actor_id(self, caplog):
        """Without a profile there is no id to log."""
        with caplog.at_level(logging.INFO, logger="mcp_server.audit"):
            audit_log("health.check", "server")

        assert not hasattr(caplog.records[-1], "actor_id")
