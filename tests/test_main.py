"""Tests for main module."""

from unittest.mock import patch

import pytest


class TestHealthCheck:
    """Tests for health_check tool."""

    def test_health_check_is_registered(self):
        """Test health_check is registered as a tool."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        assert "health_check" in tools

    def test_health_check_has_description(self):
        """Test health_check tool has proper description."""
        from mcp_server.main import mcp

        tool = mcp._tool_manager._tools.get("health_check")
        assert tool is not None
        assert "MCP server is running" in tool.description


class TestMCPServer:
    """Tests for MCP server initialization."""

    def test_mcp_server_exists(self):
        """Test MCP server instance is created."""
        from mcp_server.main import mcp

        assert mcp is not None

    def test_mcp_server_name(self):
        """Test MCP server has correct name from settings."""
        from mcp_server.config import settings
        from mcp_server.main import mcp

        assert mcp.name == settings.server_name

    def test_mcp_server_is_fastmcp_instance(self):
        """Test MCP server is a FastMCP instance."""
        from fastmcp import FastMCP

        from mcp_server.main import mcp

        assert isinstance(mcp, FastMCP)


class TestToolRegistration:
    """Tests for MCP tool registration."""

    def test_health_check_registered(self):
        """Test health_check tool is registered."""
        from mcp_server.main import mcp

        # Check that health_check is in the registered tools
        tools = mcp._tool_manager._tools
        assert "health_check" in tools

    def test_admin_user_tools_registered(self):
        """Test admin user management tools are registered."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        expected_tools = [
            "get_user_by_email",
            "list_users",
            "get_user_details",
            "get_user_statistics",
        ]
        for tool in expected_tools:
            assert tool in tools, f"Expected tool '{tool}' to be registered"

    def test_admin_venue_tools_registered(self):
        """Test admin venue management tools are registered."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        expected_tools = [
            "list_venues",
            "get_venue_details",
            "get_venue_statistics",
            "search_venues",
        ]
        for tool in expected_tools:
            assert tool in tools, f"Expected tool '{tool}' to be registered"

    def test_admin_booking_tools_registered(self):
        """Test admin booking management tools are registered."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        expected_tools = [
            "list_bookings",
            "get_booking_details",
            "get_booking_statistics",
        ]
        for tool in expected_tools:
            assert tool in tools, f"Expected tool '{tool}' to be registered"

    def test_admin_analytics_tools_registered(self):
        """Test admin analytics tools are registered."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        expected_tools = [
            "check_system_health",
            "get_platform_statistics",
        ]
        for tool in expected_tools:
            assert tool in tools, f"Expected tool '{tool}' to be registered"

    def test_admin_quote_tools_registered(self):
        """Test admin quote request tools are registered."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        expected_tools = [
            "list_quote_requests",
            "get_quote_request_details",
            "get_quote_request_statistics",
        ]
        for tool in expected_tools:
            assert tool in tools, f"Expected tool '{tool}' to be registered"

    def test_manager_venue_tools_registered(self):
        """Test manager venue tools are registered (with role-prefixed names for duplicates)."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        expected_tools = [
            "list_my_venues",
            "manager_get_venue_details",
            "update_venue",
            "manager_get_venue_statistics",
            "list_venue_spaces",
            "list_venue_services",
        ]
        for tool in expected_tools:
            assert tool in tools, f"Expected tool '{tool}' to be registered"

    def test_manager_booking_tools_registered(self):
        """Test manager booking tools are registered (with role-prefixed names for duplicates)."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        expected_tools = [
            "manager_list_bookings",
            "manager_get_booking_details",
            "update_booking_status",
            "create_quick_booking",
            "search_bookings",
        ]
        for tool in expected_tools:
            assert tool in tools, f"Expected tool '{tool}' to be registered"

    def test_manager_calendar_tools_registered(self):
        """Test manager calendar tools are registered."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        expected_tools = [
            "get_calendar_events",
            "check_availability",
            "add_closure",
            "list_discounts",
        ]
        for tool in expected_tools:
            assert tool in tools, f"Expected tool '{tool}' to be registered"

    def test_manager_revenue_tools_registered(self):
        """Test manager revenue tools are registered."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        expected_tools = [
            "get_revenue",
            "get_statistics",
            "analyze_venue_performance",
        ]
        for tool in expected_tools:
            assert tool in tools, f"Expected tool '{tool}' to be registered"

    def test_manager_notification_tools_registered(self):
        """Test manager notification tools are registered (with role-prefixed names)."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        expected_tools = [
            "manager_list_notifications",
            "manager_mark_notification_read",
        ]
        for tool in expected_tools:
            assert tool in tools, f"Expected tool '{tool}' to be registered"

    def test_partner_quote_tools_registered(self):
        """Test partner quote request tools are registered (with role-prefixed names for duplicates)."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        expected_tools = [
            "partner_list_quote_requests",
            "partner_get_quote_request_details",
            "accept_quote_request",
            "reject_quote_request",
            "partner_get_quote_request_statistics",
        ]
        for tool in expected_tools:
            assert tool in tools, f"Expected tool '{tool}' to be registered"

    def test_partner_service_tools_registered(self):
        """Test partner service management tools are registered."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        expected_tools = [
            "list_services",
            "get_service_details",
            "create_service",
            "update_service",
            "delete_service",
        ]
        for tool in expected_tools:
            assert tool in tools, f"Expected tool '{tool}' to be registered"

    def test_customer_tools_are_exactly_these(self):
        """Each customer tool calls an endpoint that exists. A tool without one is not registered."""
        from mcp_server.main import mcp

        tools = mcp._tool_manager._tools
        customer_tools = {
            name for name, tool in tools.items() if "customer" in (tool.tags or set())
        }

        assert customer_tools == {
            "customer_search_venues",
            "list_venue_filters",
            "customer_get_venue_details",
            "check_venue_availability",
            "check_multiple_venues_availability",
            "list_my_bookings",
            "customer_get_booking_details",
            "request_booking_cancellation",
            "get_profile",
            "update_profile",
        }


class TestMain:
    """Tests for main function."""

    def test_main_function_exists(self):
        """Test main function is defined."""
        from mcp_server.main import main

        assert callable(main)

    @patch("mcp_server.main.mcp")
    @patch("mcp_server.main.logger")
    def test_main_logs_startup_info(self, mock_logger, mock_mcp):
        """Test main function logs startup information."""
        from mcp_server.main import main

        main()

        # Check that info was logged
        assert mock_logger.info.called
        # Should log server name and API URL
        calls = [str(call) for call in mock_logger.info.call_args_list]
        assert any("Starting" in str(call) for call in calls)
        assert any("API Base URL" in str(call) for call in calls)

    @patch("mcp_server.main.mcp")
    @patch("mcp_server.main.logger")
    def test_main_calls_mcp_run(self, mock_logger, mock_mcp):
        """Test main function calls mcp.run()."""
        from mcp_server.main import main

        main()

        mock_mcp.run.assert_called_once()


class TestLogging:
    """Tests for logging configuration."""

    def test_logger_exists(self):
        """Test logger is configured."""
        from mcp_server.main import logger

        assert logger is not None
        assert logger.name == "mcp_server.main"

    def test_logging_level_valid(self):
        """Test logging level is a valid level."""
        import logging

        from mcp_server.config import settings

        # Verify the log level from settings is valid
        level = getattr(logging, settings.log_level.upper(), None)
        assert level is not None
        assert isinstance(level, int)


class TestVersionInfo:
    """Tests for version information."""

    def test_version_exists(self):
        """Test version is defined in __init__.py."""
        from mcp_server import __version__

        assert __version__ is not None
        assert isinstance(__version__, str)

    def test_version_format(self):
        """Test version follows semver format."""
        from mcp_server import __version__

        parts = __version__.split(".")
        assert len(parts) == 3
        for part in parts:
            assert part.isdigit()

    def test_version_matches_config(self):
        """Test version matches server_version in config."""
        from mcp_server import __version__
        from mcp_server.config import Settings

        settings = Settings()
        assert __version__ == settings.server_version


# Tools that change something. Every other tool only reads.
WRITE_TOOLS = {
    "update_venue": False,
    "update_booking_status": True,
    "create_quick_booking": False,
    "add_closure": False,
    "manager_mark_notification_read": False,
    "partner_mark_notification_read": False,
    "accept_quote_request": False,
    "reject_quote_request": True,
    "create_service": False,
    "update_service": False,
    "delete_service": True,
    "request_booking_cancellation": True,
    "update_profile": False,
}


class TestToolAnnotations:
    """Clients decide from these hints whether a call needs a person's approval."""

    def tools(self):
        # Read synchronously: asyncio.run would close the event loop that the
        # hosted-mode tests share.
        from mcp_server.main import mcp

        return mcp._tool_manager._tools

    def test_every_tool_says_whether_it_reads_or_writes(self):
        """A tool without a read-only hint is treated as a write by careful clients."""
        missing = [
            name
            for name, tool in self.tools().items()
            if tool.annotations is None or tool.annotations.readOnlyHint is None
        ]

        assert missing == []

    def test_read_tools_are_marked_read_only(self):
        """A lookup must not wait for approval or be simulated."""
        wrongly_writing = [
            name
            for name, tool in self.tools().items()
            if name not in WRITE_TOOLS and tool.annotations.readOnlyHint is not True
        ]

        assert wrongly_writing == []

    def test_write_tools_are_marked_as_writes(self):
        """A tool that changes something must never claim to be read-only."""
        tools = self.tools()

        assert set(WRITE_TOOLS) <= set(tools)
        for name, destructive in WRITE_TOOLS.items():
            annotations = tools[name].annotations
            assert annotations.readOnlyHint is False, name
            assert annotations.destructiveHint is destructive, name
