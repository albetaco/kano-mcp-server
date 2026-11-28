"""Which tools a caller is shown."""

from typing import Sequence

from fastmcp.server.dependencies import get_access_token
from fastmcp.server.middleware import Middleware, MiddlewareContext
from fastmcp.tools.tool import Tool

from mcp_server.config import settings

# A tool with this tag is listed for every caller.
PUBLIC = "public"


class RoleToolFilter(Middleware):
    """
    List only the tools that match the caller's roles.

    Every tool is registered with one audience tag: a role name or "public".
    A hosted server shows a caller the public tools and the tools of the
    roles the Mobile API reports for the caller's token. A tool without an
    audience tag is shown to nobody.

    This decides what a caller sees, not what a caller may do. Each tool
    still checks the caller's role when it runs, and the Mobile API enforces
    every permission.

    A stdio server serves one local user and lists every tool.
    """

    async def on_list_tools(self, context: MiddlewareContext, call_next) -> Sequence[Tool]:
        tools = await call_next(context)
        if not settings.is_hosted:
            return tools

        verified = get_access_token()
        roles = set(verified.scopes) if verified else set()
        return [tool for tool in tools if PUBLIC in tool.tags or tool.tags & roles]
