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
    Check if the MCP server is running and can connect to the Mobile API.

    Returns:
        Health status message
    """
    try:
        from mcp_server.api.client import BaseAPIClient

        async with BaseAPIClient() as client:
            response = await client.get("/health/")
            return f"MCP Server is healthy. Mobile API status: {response.data.get('status', 'unknown')}"
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return f"MCP Server is running but Mobile API connection failed: {str(e)}"


def main():
    """Run the MCP server."""
    logger.info(f"Starting {settings.server_name} v{settings.server_version}")
    logger.info(f"API Base URL: {settings.api_url}")
    mcp.run()


if __name__ == "__main__":
    main()

