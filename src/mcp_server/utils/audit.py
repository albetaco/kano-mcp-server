"""Audit logging for sensitive and mutating actions (no PII)."""

import hashlib
import logging
from typing import Any, Dict, Optional

# Dedicated logger so audit events can be filtered or shipped separately
_AUDIT_LOGGER = logging.getLogger("mcp_server.audit")


def _actor_hint(user_profile: Optional[Dict[str, Any]]) -> str:
    """Return a non-PII actor identifier (role or hashed user id)."""
    if not user_profile:
        return "unknown"
    roles = user_profile.get("roles") or {}
    if roles.get("is_staff") or roles.get("is_superuser") or roles.get("is_admin"):
        return "admin"
    if roles.get("is_manager"):
        return "manager"
    if roles.get("is_partner"):
        return "partner"
    if roles.get("is_customer") or not roles:
        return "customer"
    # Fallback: hash of user id if present (no email/name)
    user_id = user_profile.get("id") or user_profile.get("user_id")
    if user_id is not None:
        return f"user:{hashlib.sha256(str(user_id).encode()).hexdigest()[:12]}"
    return "unknown"


def _actor_id(user_profile: Optional[Dict[str, Any]]) -> Optional[str]:
    """Return the caller's id: a user UUID or a service token id. Never an email."""
    if not user_profile:
        return None
    actor_id = (user_profile.get("user") or {}).get("id")
    return str(actor_id) if actor_id is not None else None


def audit_log(
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    outcome: str = "success",
    reason: Optional[str] = None,
    user_profile: Optional[Dict[str, Any]] = None,
    **extra: Any,
) -> None:
    """
    Emit a structured audit event (no PII).

    Use for sensitive or mutating operations: booking status change, quote
    accept/reject, request_booking_cancellation, admin user lookup, etc.

    Args:
        action: Action type (e.g. "booking.status_change", "quote.accept").
        resource_type: Resource kind (e.g. "booking", "quote_request").
        resource_id: Optional resource id (e.g. booking id, quote id).
        outcome: "success" or "failure".
        reason: Optional reason (e.g. rejection reason; keep short, no PII).
        user_profile: Current user profile (used to derive actor_role and
            actor_id; email and name are never logged).
        **extra: Additional context (e.g. venue_slug); must not contain PII.
    """
    actor_role = _actor_hint(user_profile)
    payload: Dict[str, Any] = {
        "audit": True,
        "action": action,
        "resource_type": resource_type,
        "actor_role": actor_role,
        "outcome": outcome,
    }
    actor_id = _actor_id(user_profile)
    if actor_id is not None:
        payload["actor_id"] = actor_id
    if resource_id is not None:
        payload["resource_id"] = resource_id
    if reason is not None:
        payload["reason"] = reason[:500]  # Cap length
    payload.update(extra)

    # Log as INFO so it's always captured at default level
    _AUDIT_LOGGER.info(
        "audit: %s %s %s",
        action,
        resource_type,
        outcome,
        extra=payload,
    )
