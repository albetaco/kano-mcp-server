# Admin User Guide

## Overview

As an Admin, you have full access to the KanoParty platform through the MCP server. You can manage users, monitor venues and bookings, view platform analytics, and ensure system health.

## Available Tools

### User Management

#### `get_user_by_email`
Look up a specific user by their email address.

```
"Find the user with email john@example.com"
```

**Parameters:**
- `email` (required): The user's email address

**Example Response:**
```
User Profile:
  Name: John Smith
  Email: john@example.com
  Roles: Customer, Manager
  ID: usr_12345
```

#### `list_users`
List all users on the platform with optional filtering.

```
"Show me all users"
"List users who registered last month"
"Show me all manager accounts"
```

**Parameters:**
- `role` (optional): Filter by role (admin, manager, partner, customer)
- `start_date` (optional): Filter by registration date
- `end_date` (optional): Filter by registration date
- `page` (optional): Page number for pagination
- `page_size` (optional): Results per page

#### `get_user_details`
Get detailed information about a specific user.

```
"Show me details for user usr_12345"
```

**Parameters:**
- `user_id` (required): The user's ID

#### `get_user_statistics`
Get platform-wide user statistics.

```
"Show me user statistics"
"How many users registered this month?"
```

**Parameters:**
- `start_date` (optional): Start date for statistics
- `end_date` (optional): End date for statistics

---

### Venue Management

#### `list_venues`
List all venues on the platform.

```
"Show me all venues"
"List venues in Athens"
"Show inactive venues"
```

**Parameters:**
- `status` (optional): Filter by status (active, inactive, pending)
- `location` (optional): Filter by location
- `page` (optional): Page number
- `page_size` (optional): Results per page

#### `get_venue_details`
Get detailed information about a specific venue.

```
"Show me details for venue kids-party-zone"
```

**Parameters:**
- `venue_slug` (required): The venue's slug identifier

#### `get_venue_statistics`
Get statistics for venues.

```
"Show me venue statistics"
"What are the top performing venues?"
```

**Parameters:**
- `venue_slug` (optional): Specific venue, or all venues if not provided
- `start_date` (optional): Start date for statistics
- `end_date` (optional): End date for statistics

#### `search_venues`
Search for venues by name, location, or features.

```
"Search for venues with pools"
"Find venues in Piraeus"
```

**Parameters:**
- `query` (required): Search query
- `location` (optional): Filter by location
- `venue_type` (optional): Filter by venue type

---

### Booking Management

#### `list_bookings`
List all bookings on the platform.

```
"Show me all bookings for today"
"List cancelled bookings this week"
"Show bookings for venue kids-party-zone"
```

**Parameters:**
- `venue_slug` (optional): Filter by venue
- `status` (optional): Filter by status (pending, confirmed, cancelled, completed)
- `start_date` (optional): Filter by date range
- `end_date` (optional): Filter by date range
- `page` (optional): Page number
- `page_size` (optional): Results per page

#### `get_booking_details`
Get detailed information about a specific booking.

```
"Show me booking BK12345"
```

**Parameters:**
- `booking_id` (required): The booking ID

#### `get_booking_statistics`
Get platform-wide booking statistics.

```
"Show me booking statistics for this month"
"What's the total revenue from bookings?"
```

**Parameters:**
- `start_date` (optional): Start date
- `end_date` (optional): End date
- `venue_slug` (optional): Filter by venue

#### `get_payment_transactions`
View payment transactions.

```
"Show me payment transactions for today"
"List failed payments this week"
```

**Parameters:**
- `status` (optional): Filter by status (successful, failed, pending, refunded)
- `start_date` (optional): Start date
- `end_date` (optional): End date
- `page` (optional): Page number

---

### System Health & Analytics

#### `check_system_health`
Check the overall health of the platform.

```
"Check system health"
"Is the platform running normally?"
```

**Example Response:**
```
System Health Check:
  ✅ API Status: Healthy
  ✅ Database: Connected
  ✅ Cache: Available
  📊 Response Time: 145ms
```

#### `get_platform_statistics`
Get comprehensive platform statistics.

```
"Show me platform statistics"
"What's the overall platform performance?"
```

**Parameters:**
- `start_date` (optional): Start date
- `end_date` (optional): End date

#### `get_api_errors`
View recent API errors for troubleshooting.

```
"Show me API errors from today"
"What errors occurred this week?"
```

**Parameters:**
- `start_date` (optional): Start date
- `end_date` (optional): End date
- `severity` (optional): Filter by severity (error, warning, critical)

#### `generate_platform_report`
Generate a comprehensive platform report.

```
"Generate a platform report for last month"
"Create a weekly performance report"
```

**Parameters:**
- `report_type` (optional): Type of report (daily, weekly, monthly)
- `start_date` (optional): Start date
- `end_date` (optional): End date

---

### Quote Request Management

#### `list_quote_requests`
List all quote requests on the platform.

```
"Show me all quote requests"
"List pending quote requests"
```

**Parameters:**
- `status` (optional): Filter by status (pending, accepted, rejected, expired)
- `start_date` (optional): Start date
- `end_date` (optional): End date
- `page` (optional): Page number

#### `get_quote_request_details`
Get details of a specific quote request.

```
"Show me quote request QR12345"
```

**Parameters:**
- `quote_request_id` (required): The quote request ID

#### `get_quote_request_statistics`
Get statistics about quote requests.

```
"Show me quote request statistics"
"What's the quote conversion rate?"
```

**Parameters:**
- `start_date` (optional): Start date
- `end_date` (optional): End date

---

## Common Workflows

### Daily Health Check
```
1. "Check system health"
2. "Show me API errors from today"
3. "Show me platform statistics for today"
```

### User Investigation
```
1. "Find the user with email user@example.com"
2. "Show me their booking history"
3. "Check their account status"
```

### Revenue Analysis
```
1. "Show me booking statistics for this month"
2. "What are the top performing venues?"
3. "Generate a monthly platform report"
```

---

## Tips

- Use natural language dates like "today", "yesterday", "last week", "this month"
- Filter large result sets using pagination parameters
- Combine filters for more targeted results
- Use the health check tool regularly to monitor platform status

