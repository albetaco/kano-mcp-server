# API Reference

This document provides a complete reference of all MCP tools available in the KanoParty MCP Server.

## Overview

The MCP server exposes tools organized by user role:

| Role | Tool Count | Module |
|------|------------|--------|
| Admin | 18 | `tools/admin/` |
| Manager | 17 | `tools/manager/` |
| Partner | 8 | `tools/partner/` |
| Customer | 10 | `tools/customer/` |

---

## Admin Tools

### User Management

#### `get_user_by_email`
Look up a user by email address.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `email` | string | Yes | User's email address |

**Returns:** User profile with name, email, roles, and ID.

---

#### `list_users`
List all users with optional filtering.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `role` | string | No | Filter by role (admin, manager, partner, customer) |
| `start_date` | string | No | Filter by registration date (ISO or natural language) |
| `end_date` | string | No | Filter by registration date |
| `page` | integer | No | Page number |
| `page_size` | integer | No | Results per page |

**Returns:** List of users matching criteria.

---

#### `get_user_details`
Get detailed information about a specific user.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `user_id` | string | Yes | The user's ID |

**Returns:** Detailed user information including profile, roles, and activity.

---

#### `get_user_statistics`
Get platform-wide user statistics.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `start_date` | string | No | Start date for statistics |
| `end_date` | string | No | End date for statistics |

**Returns:** User statistics including total users, new registrations, and role breakdown.

---

### Venue Management

#### `list_venues`
List all venues on the platform.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `status` | string | No | Filter by status (active, inactive, pending) |
| `location` | string | No | Filter by location |
| `page` | integer | No | Page number |
| `page_size` | integer | No | Results per page |

**Returns:** List of venues with name, status, and address.

---

#### `get_venue_details`
Get detailed venue information.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue's slug identifier |

**Returns:** Detailed venue information including spaces, services, and contact info.

---

#### `get_venue_statistics`
Get venue statistics.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | No | Specific venue or all venues |
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |

**Returns:** Venue performance statistics.

---

#### `search_venues`
Search for venues.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` | string | Yes | Search query |
| `location` | string | No | Location filter |
| `venue_type` | string | No | Venue type filter |

**Returns:** Matching venues.

---

### Booking Management

#### `list_bookings`
List all bookings.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | No | Filter by venue |
| `status` | string | No | Filter by status (pending, confirmed, cancelled, completed) |
| `start_date` | string | No | Filter by date range |
| `end_date` | string | No | Filter by date range |
| `page` | integer | No | Page number |
| `page_size` | integer | No | Results per page |

**Returns:** List of bookings.

---

#### `get_booking_details`
Get booking details.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `booking_id` | string | Yes | Booking ID |

**Returns:** Detailed booking information.

---

#### `get_booking_statistics`
Get booking statistics.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |
| `venue_slug` | string | No | Filter by venue |

**Returns:** Booking statistics including counts and revenue.

---

### System Health & Analytics

#### `check_system_health`
Check platform health status.

**Parameters:** None

**Returns:** System health status including API, database, and cache status.

---

#### `get_platform_statistics`
Get comprehensive platform statistics.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |

**Returns:** Platform-wide statistics.

---

### Quote Request Management

#### `list_quote_requests`
List all quote requests.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `status` | string | No | Filter by status |
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |
| `page` | integer | No | Page number |

**Returns:** List of quote requests.

---

#### `get_quote_request_details`
Get quote request details.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `quote_request_id` | string | Yes | Quote request ID |

**Returns:** Detailed quote request information.

---

#### `get_quote_request_statistics`
Get quote request statistics.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |

**Returns:** Quote request statistics.

---

## Manager Tools

### Venue Management

#### `list_my_venues`
List venues you manage.

**Parameters:** None

**Returns:** List of your managed venues.

---

#### `get_venue_details` (Manager)
Get details for one of your venues.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue's slug |

**Returns:** Detailed venue information.

---

#### `update_venue`
Update venue information.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue's slug |
| `name` | string | No | New name |
| `description` | string | No | New description |
| `phone` | string | No | New phone |
| `email` | string | No | New email |
| `address` | string | No | New address |

**Returns:** Updated venue confirmation.

---

#### `get_venue_statistics` (Manager)
Get statistics for your venues.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | No | Specific venue |
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |

**Returns:** Venue performance statistics.

---

#### `list_venue_spaces`
List spaces within a venue.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue's slug |

**Returns:** List of spaces.

---

#### `list_venue_services`
List services offered by a venue.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue's slug |

**Returns:** List of services.

---

### Booking Management

#### `list_bookings` (Manager)
List bookings for your venues.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | No | Filter by venue |
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |
| `status` | string | No | Filter by status |
| `customer_email` | string | No | Filter by customer |
| `page` | integer | No | Page number |
| `page_size` | integer | No | Results per page |

**Returns:** List of bookings.

---

#### `get_booking_details` (Manager)
Get booking details.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `booking_id` | string | Yes | Booking ID |

**Returns:** Detailed booking information.

---

#### `update_booking_status`
Update booking status.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `booking_id` | string | Yes | Booking ID |
| `status` | string | Yes | New status (confirmed, cancelled, completed, no_show) |
| `reason` | string | No | Reason for change |

**Returns:** Status update confirmation.

---

#### `create_quick_booking`
Create a quick booking.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue's slug |
| `date` | string | Yes | Booking date |
| `start_time` | string | Yes | Start time |
| `end_time` | string | Yes | End time |
| `guest_count` | integer | Yes | Number of guests |
| `customer_name` | string | Yes | Customer name |
| `customer_phone` | string | Yes | Customer phone |
| `customer_email` | string | No | Customer email |
| `space_id` | string | No | Specific space |
| `notes` | string | No | Additional notes |

**Returns:** Booking confirmation.

---

#### `search_bookings`
Search bookings.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` | string | Yes | Search query |
| `venue_slug` | string | No | Filter by venue |

**Returns:** Matching bookings.

---

### Calendar & Availability

#### `get_calendar_events`
Get calendar events.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | No | Filter by venue |
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |
| `event_type` | string | No | Filter by type (booking, closure, discount) |

**Returns:** Calendar events.

---

#### `check_availability`
Check venue availability.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue's slug |
| `date` | string | Yes | Date to check |
| `space_id` | string | No | Specific space |

**Returns:** Availability information.

---

#### `add_closure`
Add a closure period.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue's slug |
| `start_date` | string | Yes | Closure start |
| `end_date` | string | Yes | Closure end |
| `reason` | string | No | Reason |
| `space_id` | string | No | Specific space |

**Returns:** Closure confirmation.

---

#### `list_discounts`
List active discounts.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | No | Filter by venue |
| `active_only` | boolean | No | Only active discounts |

**Returns:** List of discounts.

---

### Revenue & Statistics

#### `get_revenue`
Get revenue reports.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | No | Filter by venue |
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |
| `period` | string | No | Aggregation (daily, weekly, monthly) |

**Returns:** Revenue report.

---

#### `get_statistics` (Manager)
Get venue statistics.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | No | Filter by venue |
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |

**Returns:** Comprehensive statistics.

---

#### `analyze_venue_performance`
Analyze venue performance.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | No | Specific venue |
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |

**Returns:** Performance analysis.

---

### Notifications

#### `list_notifications` (Manager)
List your notifications.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `unread_only` | boolean | No | Only unread |
| `page` | integer | No | Page number |
| `page_size` | integer | No | Results per page |

**Returns:** List of notifications.

---

#### `mark_notification_read` (Manager)
Mark notification as read.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `notification_id` | string | Yes | Notification ID |

**Returns:** Confirmation.

---

## Partner Tools

### Quote Request Management

#### `list_quote_requests` (Partner)
List your quote requests.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `status` | string | No | Filter by status |
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |
| `customer_email` | string | No | Filter by customer |
| `page` | integer | No | Page number |
| `page_size` | integer | No | Results per page |

**Returns:** List of quote requests.

---

#### `get_quote_request_details` (Partner)
Get quote request details.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `quote_request_id` | string | Yes | Quote request ID |

**Returns:** Detailed quote request.

---

#### `accept_quote_request`
Accept a quote request.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `quote_request_id` | string | Yes | Quote request ID |
| `price` | number | Yes | Quoted price |
| `message` | string | No | Message to customer |
| `valid_until` | string | No | Quote validity date |

**Returns:** Acceptance confirmation.

---

#### `reject_quote_request`
Reject a quote request.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `quote_request_id` | string | Yes | Quote request ID |
| `reason` | string | No | Rejection reason |

**Returns:** Rejection confirmation.

---

#### `get_quote_request_statistics` (Partner)
Get quote request statistics.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |

**Returns:** Quote request statistics.

---

### Service Management

#### `list_services`
List your services.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `active_only` | boolean | No | Only active services |
| `category` | string | No | Filter by category |
| `page` | integer | No | Page number |
| `page_size` | integer | No | Results per page |

**Returns:** List of services.

---

#### `get_service_details`
Get service details.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `service_id` | string | Yes | Service ID |

**Returns:** Detailed service information.

---

#### `create_service`
Create a new service.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | string | Yes | Service name |
| `category` | string | Yes | Service category |
| `description` | string | Yes | Description |
| `price` | number | Yes | Price |
| `price_type` | string | No | Price type (per_person, per_event, per_hour) |
| `duration_minutes` | integer | No | Duration |
| `active` | boolean | No | Active status (default: true) |

**Returns:** Created service confirmation.

---

#### `update_service`
Update a service.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `service_id` | string | Yes | Service ID |
| `name` | string | No | New name |
| `description` | string | No | New description |
| `price` | number | No | New price |
| `active` | boolean | No | Active status |

**Returns:** Update confirmation.

---

#### `delete_service`
Delete a service.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `service_id` | string | Yes | Service ID |
| `confirm` | boolean | Yes | Must be true |

**Returns:** Deletion confirmation.

---

### Notifications

#### `list_notifications` (Partner)
List your notifications.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `unread_only` | boolean | No | Only unread |
| `notification_type` | string | No | Filter by type |
| `page` | integer | No | Page number |
| `page_size` | integer | No | Results per page |

**Returns:** List of notifications.

---

#### `mark_notification_read` (Partner)
Mark notification as read.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `notification_id` | string | Yes | Notification ID |

**Returns:** Confirmation.

---

## Customer Tools

A signed-in user finds a venue, checks when it is free and reads their own bookings. Each tool calls one endpoint of the Mobile API. A tool returns text.

A venue's address, phone and website are not shown, except the booking number of a venue that takes bookings by phone only. A booking or a quote request is made on the venue's page on the site. The link is in each answer.

### Venues

#### `customer_search_venues`
Search venues by text, by area, or both. Returns at most 10 venues. With an area, venues near it are listed separately when few are inside it.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` | string | No | Text to look for in venue names and keywords. Give `query`, `area` or both |
| `area` | string | No | Name of an area or municipality |
| `guests` | integer | No | Guests the venue must fit, 1 to 500 |
| `audience` | string | No | `kids` (default) or `adults` |
| `venue_types` | list[string] | No | Venue type names from `list_venue_filters` |
| `amenities` | list[string] | No | Amenity names from `list_venue_filters` |
| `space_type` | string | No | One space type name from `list_venue_filters` |

**Returns:** Each venue with its slug, types, lowest prices, how it is booked and its page on the site.

---

#### `list_venue_filters`
List the names that `customer_search_venues` filters by. The search matches a name as it is written here.

**Parameters:** None

**Returns:** Venue types, space types, amenities, areas and municipalities.

---

#### `customer_get_venue_details`
Describe one venue.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue slug from `customer_search_venues` |

**Returns:** Description, age range, spaces with capacity and base fee, menus, services, photo count and how the venue is booked.

---

### Availability

#### `check_venue_availability`
Check which spaces and time slots of a venue are free on a date. Time slots are fixed by the venue. The answer does not say how many other guests are booked.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue slug |
| `date` | string | Yes | YYYY-MM-DD or a phrase such as "tomorrow". Not in the past |
| `kids` | integer | No | Children in the party, 0 to 500 |
| `adults` | integer | No | Adults in the party, 0 to 500 |

**Returns:** Each space, whether it takes parties that day, and whether the party fits each time slot. Without a party size, "fits" means only that the slot still takes a party.

---

#### `check_multiple_venues_availability`
Compare up to 10 venues on one date. A venue counts as fitting only when one of its time slots fits the party.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slugs` | list[string] | Yes | 1 to 10 venue slugs |
| `date` | string | Yes | YYYY-MM-DD or a phrase such as "tomorrow" |
| `kids` | integer | No | Children in the party |
| `adults` | integer | No | Adults in the party |

**Returns:** For each venue whether the party fits, and in which time slots.

---

### Bookings

#### `list_my_bookings`
List the signed-in user's own bookings, and the bookings of parties that someone shared with them. A checkout that was never finished is not listed.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `when` | string | No | `upcoming` (soonest first) or `past` (latest first) |
| `status` | string | No | One of `pending_approval`, `approved_awaiting_payment`, `confirmed`, `rejected`, `requested_cancellation`, `cancelled`, `proposals_sent`, `capture_failed` |
| `start_date` | string | No | First date |
| `end_date` | string | No | Last date |
| `venue_slug` | string | No | Bookings at one venue |
| `page` | integer | No | Page number |
| `page_size` | integer | No | 20 by default, 100 at most |

**Returns:** Each booking with date and time, venue and space, state, guests, price and id. The state is a label in the user's language with a stable code in brackets. A shared booking shows no price.

---

#### `customer_get_booking_details`
Show one of the user's bookings.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `booking_id` | string | Yes | Booking id from `list_my_bookings` |

**Returns:** State, venue and time, guests, price and deposit, menus and services, the note to the venue, the policy that was accepted, the page on the site, and whether a cancellation can still be asked for.

---

#### `request_booking_cancellation`
Ask for a booking to be cancelled. This is a request: the venue or KanoParty staff confirm it afterwards. The call cancels nothing and refunds nothing.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `booking_id` | string | Yes | Booking id from `list_my_bookings` |
| `reason` | string | Yes | Why the user wants to cancel, at most 2000 characters |
| `confirm` | boolean | No | `true` sends the request. Without it the tool only says what it will send |

**Returns:** Confirmation that the request was sent, or the reason it was refused. A request is refused when the booking is already cancelled or rejected, when a cancellation was already asked for, or when the booking is less than two days away.

---

### Profile

#### `get_profile`
Show the signed-in user's profile.

**Parameters:** None

**Returns:** Name, email, phone, profile completion and roles.

---

#### `update_profile`
Change the first name, last name or phone. The email cannot be changed here.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `first_name` | string | No | New first name |
| `last_name` | string | No | New last name |
| `phone` | string | No | New phone number. An empty string clears it |

**Returns:** The profile after the change.
