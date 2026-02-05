"""Logging configuration: structured (JSON) or default human-readable format."""

import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any, Dict

from mcp_server.config import settings


class JSONFormatter(logging.Formatter):
    """Format log records as one JSON object per line for production aggregation."""

    def format(self, record: logging.LogRecord) -> str:
        log_dict: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
        }
        if record.exc_info:
            log_dict["exception"] = self.formatException(record.exc_info)
        # Include any extra fields (e.g. tool_name, duration_ms, audit)
        for key, value in record.__dict__.items():
            if (
                key
                not in (
                    "name",
                    "msg",
                    "args",
                    "created",
                    "filename",
                    "funcName",
                    "levelname",
                    "levelno",
                    "lineno",
                    "module",
                    "msecs",
                    "pathname",
                    "process",
                    "processName",
                    "relativeCreated",
                    "stack_info",
                    "exc_info",
                    "exc_text",
                    "thread",
                    "threadName",
                    "message",
                    "taskName",
                )
                and value is not None
            ):
                log_dict[key] = value
        return json.dumps(log_dict, default=str)


def setup_logging() -> None:
    """
    Configure root logger with format from settings.

    - log_format=json: one JSON object per line (for Datadog, ELK, etc.)
    - log_format=default: human-readable (asctime, name, level, message)

    Call early (e.g. in main.py before other imports that log).
    """
    root = logging.getLogger()
    root.setLevel(getattr(logging, settings.log_level.upper()))

    # Remove existing handlers so we don't duplicate
    for h in root.handlers[:]:
        root.removeHandler(h)

    # Use stderr so stdout is reserved for JSON-RPC when running over stdio transport.
    handler = logging.StreamHandler(sys.stderr)
    handler.setLevel(getattr(logging, settings.log_level.upper()))

    if settings.log_format == "json":
        handler.setFormatter(JSONFormatter())
    else:
        handler.setFormatter(
            logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
        )

    root.addHandler(handler)
