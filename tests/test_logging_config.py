"""Tests for logging configuration (JSON formatter and setup_logging)."""

import json
import logging
import sys
from unittest.mock import patch

import pytest

from mcp_server.logging_config import JSONFormatter, setup_logging


class TestJSONFormatter:
    """Tests for JSONFormatter."""

    def test_format_produces_valid_json(self):
        """Format returns a single line of valid JSON."""
        formatter = JSONFormatter()
        record = logging.LogRecord(
            name="test.logger",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="Hello %s",
            args=("world",),
            exc_info=None,
        )
        result = formatter.format(record)
        parsed = json.loads(result)
        assert "timestamp" in parsed
        assert parsed["level"] == "INFO"
        assert parsed["message"] == "Hello world"
        assert parsed["logger"] == "test.logger"

    def test_format_includes_extra_fields(self):
        """Extra attributes on the record are included in JSON (e.g. audit)."""
        formatter = JSONFormatter()
        record = logging.LogRecord(
            name="mcp_server.audit",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="audit: test user success",
            args=(),
            exc_info=None,
        )
        record.audit = True
        record.action = "user.get_by_email"
        record.resource_type = "user"
        record.actor_role = "admin"
        record.outcome = "success"
        result = formatter.format(record)
        parsed = json.loads(result)
        assert parsed["audit"] is True
        assert parsed["action"] == "user.get_by_email"
        assert parsed["resource_type"] == "user"
        assert parsed["actor_role"] == "admin"
        assert parsed["outcome"] == "success"

    def test_format_excludes_standard_record_attrs(self):
        """Standard LogRecord attrs (pathname, funcName, etc.) are not in JSON."""
        formatter = JSONFormatter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="/path/file.py",
            lineno=42,
            msg="msg",
            args=(),
            exc_info=None,
        )
        result = formatter.format(record)
        parsed = json.loads(result)
        assert "message" in parsed
        assert "level" in parsed
        assert "logger" in parsed
        assert "timestamp" in parsed
        # Internal record attrs should not appear as top-level keys
        assert "pathname" not in parsed
        assert "funcName" not in parsed

    def test_format_exception_included_when_present(self):
        """When exc_info is set, exception is in JSON."""
        formatter = JSONFormatter()
        try:
            raise ValueError("test error")
        except ValueError:
            exc_info = sys.exc_info()
        record = logging.LogRecord(
            name="test",
            level=logging.ERROR,
            pathname="",
            lineno=0,
            msg="Failed",
            args=(),
            exc_info=exc_info,
        )
        result = formatter.format(record)
        parsed = json.loads(result)
        assert "exception" in parsed
        assert "ValueError" in parsed["exception"]
        assert "test error" in parsed["exception"]


class TestSetupLogging:
    """Tests for setup_logging."""

    def test_setup_logging_does_not_raise(self):
        """setup_logging runs without error with default settings."""
        with patch("mcp_server.logging_config.settings") as mock_settings:
            mock_settings.log_level = "INFO"
            mock_settings.log_format = "default"
            setup_logging()
        root = logging.getLogger()
        assert root.level == logging.INFO

    def test_setup_logging_json_sets_formatter(self):
        """When log_format is json, handler gets JSONFormatter."""
        with patch("mcp_server.logging_config.settings") as mock_settings:
            mock_settings.log_level = "DEBUG"
            mock_settings.log_format = "json"
            setup_logging()
        root = logging.getLogger()
        assert root.handlers
        for h in root.handlers:
            if hasattr(h, "formatter") and h.formatter is not None:
                assert isinstance(h.formatter, JSONFormatter)
                break
        else:
            pytest.fail("No handler with JSONFormatter found")
