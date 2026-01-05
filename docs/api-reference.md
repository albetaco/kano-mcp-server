# API Reference

This document provides a complete reference of all MCP tools available in the KanoParty MCP Server.

## Overview

The MCP server exposes tools organized by user role:

| Role | Tool Count | Module |
|------|------------|--------|
| Admin | 18 | `tools/admin/` |
| Manager | 17 | `tools/manager/` |
| Partner | 8 | `tools/partner/` |
| Customer | 16 | `tools/customer/` |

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

#### `get_payment_transactions`
View payment transactions.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `status` | string | No | Filter by status (successful, failed, pending, refunded) |
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |
| `page` | integer | No | Page number |

**Returns:** List of payment transactions.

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

#### `get_api_errors`
View recent API errors.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |
| `severity` | string | No | Filter by severity (error, warning, critical) |

**Returns:** List of API errors.

---

#### `generate_platform_report`
Generate platform report.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `report_type` | string | No | Report type (daily, weekly, monthly) |
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |

**Returns:** Comprehensive platform report.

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

### Venue Discovery

#### `search_venues` (Customer)
Search for venues.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` | string | Yes | Search query |
| `location` | string | No | Location filter |
| `capacity` | integer | No | Minimum capacity |
| `venue_type` | string | No | Venue type |

**Returns:** Matching venues.

---

#### `filter_venues`
Filter venues by criteria.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `age_range` | string | No | Suitable age range |
| `min_capacity` | integer | No | Minimum capacity |
| `max_capacity` | integer | No | Maximum capacity |
| `amenities` | list[string] | No | Required amenities |
| `venue_type` | string | No | Venue type |
| `price_range` | string | No | Price range |

**Returns:** Filtered venues.

---

#### `get_venue_details` (Customer)
Get venue details.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue's slug |

**Returns:** Detailed venue information.

---

#### `get_venue_recommendations`
Get venue recommendations.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `preferences` | list[string] | No | User preferences |
| `location` | string | No | Preferred location |
| `event_type` | string | No | Event type |

**Returns:** Recommended venues.

---

### Availability

#### `check_venue_availability`
Check venue availability.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue's slug |
| `date` | string | Yes | Date to check |
| `guest_count` | integer | No | Expected guests |

**Returns:** Availability status and time slots.

---

#### `get_available_time_slots`
Get available time slots.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue's slug |
| `date` | string | Yes | Date to check |
| `space_slug` | string | No | Specific space |
| `duration_hours` | integer | No | Required duration |

**Returns:** Available time slots.

---

#### `check_space_availability`
Check specific space availability.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slug` | string | Yes | Venue's slug |
| `space_slug` | string | Yes | Space's slug |
| `date` | string | Yes | Date to check |
| `start_time` | string | No | Desired start time |
| `end_time` | string | No | Desired end time |

**Returns:** Space availability.

---

#### `check_multiple_venues_availability`
Check multiple venues at once.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `venue_slugs` | string | Yes | Comma-separated slugs (max 10) |
| `date` | string | Yes | Date to check |
| `guest_count` | integer | No | Expected guests |

**Returns:** Availability for all venues.

---

### Booking Management

#### `list_my_bookings`
List your bookings.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `status` | string | No | Filter by status |
| `upcoming_only` | boolean | No | Only upcoming |
| `past_only` | boolean | No | Only past |
| `page` | integer | No | Page number |
| `page_size` | integer | No | Results per page |

**Returns:** Your bookings.

---

#### `get_booking_details` (Customer)
Get booking details.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `booking_id` | string | Yes | Booking ID |

**Returns:** Detailed booking information.

---

#### `cancel_booking`
Cancel a booking.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `booking_id` | string | Yes | Booking ID |
| `reason` | string | No | Cancellation reason |
| `confirm` | boolean | Yes | Must be true |

**Returns:** Cancellation confirmation and refund info.

---

#### `get_booking_history`
Get booking history.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `start_date` | string | No | Start date |
| `end_date` | string | No | End date |
| `venue_slug` | string | No | Filter by venue |
| `page` | integer | No | Page number |
| `page_size` | integer | No | Results per page |

**Returns:** Booking history with statistics.

---

#### `get_booking_reminders`
Get upcoming booking reminders.

**Parameters:** None

**Returns:** Reminders for upcoming bookings.

---

### Profile Management

#### `get_profile`
Get your profile.

**Parameters:** None

**Returns:** Your profile information.

---

#### `update_profile`
Update your profile.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `first_name` | string | No | New first name |
| `last_name` | string | No | New last name |
| `phone` | string | No | New phone |
| `email` | string | No | New email |

**Returns:** Updated profile.

---

#### `get_account_settings`
Get account settings.

**Parameters:** None

**Returns:** Account settings.

---

### Support

#### `get_faq_answers`
Get FAQ answers.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` | string | No | Question or keyword |
| `category` | string | No | FAQ category |

**Returns:** Relevant FAQ answers.

---

#### `get_contact_information`
Get support contact info.

**Parameters:** None

**Returns:** Contact information.

---

#### `get_platform_information`
Get platform policies.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `info_type` | string | No | Type (terms, privacy, about) |

**Returns:** Requested information.

