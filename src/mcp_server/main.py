"""FastMCP server entry point."""

import logging
import sys

from fastmcp import FastMCP

from mcp_server.config import settings

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = FastMCP(settings.server_name)


@mcp.tool()
async def health_check() -> str:
    """
    Check if the MCP server is running.

    Returns:
        Health status message
    """
    return "MCP Server is running and ready to process requests."


def main():
    """Run the MCP server."""
    logger.info(f"Starting {settings.server_name} v{settings.server_version}")
    logger.info(f"API Base URL: {settings.api_url}")
    mcp.run()


if __name__ == "__main__":
    main()

