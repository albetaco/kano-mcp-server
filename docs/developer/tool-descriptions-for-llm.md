# Tool Descriptions for LLM Use

The MCP server exposes tools to AI assistants (LLMs). FastMCP sends each tool's **name** and **description** (from the function docstring) to the client. The LLM uses these to decide **which tool to call** and **how to map user intent to parameters**.

This guide defines how to write tool docstrings so that:

- The LLM can **match user requests** to the right tool (applicability).
- The LLM understands **when to use** a tool vs. another (capabilities).
- Parameter descriptions help the LLM **choose and format arguments** correctly.

## Docstring Structure

Use this structure for every tool. The **first paragraph** is the most important: it is the primary description the LLM sees.

```python
async def tool_name(...) -> str:
    """
    One-line action summary: what the tool does (e.g. "Search for venues by name, location, or features.").

    Use when the user wants to [specific intent]. [Optional: contrast with similar tools or role context.]

    Args:
        ctx: FastMCP context (injected by FastMCP)
        param_name: Clear description; mention format if relevant (e.g. "ISO date or natural language like 'next Saturday'").

    Returns:
        What the caller receives (list of X, confirmation message, etc.).

    Raises:
        PermissionError: When user lacks required role.
    """
```

## Guidelines

### 1. First line (summary)

- Start with a **verb** (Search, List, Get, Update, Create, Cancel, Check, …).
- Be **specific** about the domain: "List venues you manage" not "List items."
- Keep it **one sentence**; the LLM uses this as the main tool description.

### 2. "Use when" (applicability)

- Add a short **second paragraph**: "Use when the user wants to …" or "Use for …".
- This helps the LLM decide **when this tool** is the right one (e.g. "Use when the user wants to find a venue for a kids party" vs. "Use when the user wants to see their own bookings").
- Optionally mention **role** or **context** if it disambiguates: "As a venue manager, use this to …" or "Use instead of list_venues when the user manages the venue."

### 3. Parameter descriptions (Args)

**Every parameter** that the LLM or user can supply must be clearly described:

- For **dates**: "ISO format (YYYY-MM-DD) or natural language (e.g. 'next Saturday', 'tomorrow')."
- For **identifiers**: "Venue slug (e.g. 'sunset-hall')" or "Booking ID (UUID from list_bookings)."
- For **optional filters**: What they do and valid values, e.g. "Filter by status: pending, confirmed, cancelled, completed."
- **Where values come from**: When a parameter is an ID or slug, say "from list_my_venues" or "from manager_list_bookings" so the LLM knows the invocation order.
- Keep `ctx`, `api_client`, and `user_profile` in Args for developers; their descriptions can note "(injected by FastMCP)."

### 4. Invocation context

In the **"Use when"** paragraph (or a short "Context" line), state:

- **Prerequisites**: e.g. "Context: venue_slug from list_my_venues; space_id from list_venue_spaces."
- **When to call**: e.g. "Call after list_quote_requests to get quote_request_id."
- **Role and scope**: e.g. "Only returns data for venues the user manages."

This helps the LLM choose the right tool and pass valid arguments (e.g. not calling get_booking_details before list_bookings when the user said "show my bookings").

### 5. Returns and Raises

- **Returns**: One line on the **shape** of the result (e.g. "List of venues with name, address, and rating" or "Confirmation message with booking ID").
- **Raises**: List only errors that affect **which tool to call** or **what to tell the user** (e.g. PermissionError, NotFoundError). Internal API errors can be omitted from the docstring if they are handled and turned into user messages.

### 6. Optional: example user requests

For tools that are easy to confuse with others, you can add a line with example phrasings:

```text
Example user requests: "Show my venues", "List my spaces", "What venues do I manage?"
```

Keep this to one line and 1–3 short examples.

## Role and tool naming

- **Role** is enforced by `@require_role`; the LLM does not need to know the role name to call the tool, but knowing "for venue managers" in the description can help.
- Tools that differ only by role are registered with distinct names (e.g. `manager_get_venue_details` vs. `get_venue_details`). The description should make the **audience** clear (e.g. "Get detailed information about a **venue you manage**").

## What to avoid

- **Vague first line**: e.g. "Gets data" → prefer "Get detailed information about a booking, including customer and payment status."
- **Jargon without explanation**: e.g. "venue_slug" → "Venue slug (URL-friendly identifier, e.g. 'sunset-hall')."
- **Long paragraphs**: Keep the description scannable; the LLM benefits from clear, concise text.
- **Duplicating the function name**: The first line should add information, not repeat the name (e.g. avoid "List my venues. This tool lists the venues managed by the user.").

## Example: before and after

**Before (minimal):**

```python
async def list_my_venues(...) -> str:
    """
    List venues managed by the current user.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        page: Page number for pagination (optional)
        page_size: Number of results per page (optional, max 100)

    Returns:
        List of venues managed by the user

    Raises:
        PermissionError: If user doesn't have manager role
    """
```

**After (LLM-oriented):**

```python
async def list_my_venues(...) -> str:
    """
    List venues managed by the current user.

    Use when the user wants to see their venues, switch context to a venue, or
    get a list of venue names/slugs they manage. Requires manager role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        page: Page number for pagination (optional)
        page_size: Number of results per page (optional, max 100)

    Returns:
        List of venues with name, slug, and basic info.

    Raises:
        PermissionError: If user doesn't have manager role
    """
```

## References

- [Adding New Tools](./adding-tools.md) — how to implement and register tools.
- [API Reference](../api-reference.md) — full list of tools and parameters.
