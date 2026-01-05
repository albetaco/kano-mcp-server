# Manager User Guide

## Overview

As a Venue Manager, you can manage your venues, handle bookings, view revenue statistics, and manage your calendar through the MCP server.

## Available Tools

### Venue Management

#### `list_my_venues`
List all venues you manage.

```
"Show me my venues"
"List all my managed venues"
```

**Example Response:**
```
Your Venues:
1. Kids Party Zone (active)
   📍 123 Fun Street, Athens
2. Birthday Palace (active)
   📍 456 Party Ave, Piraeus
```

#### `get_venue_details`
Get detailed information about one of your venues.

```
"Show me details for kids-party-zone"
"What are the details of Birthday Palace?"
```

**Parameters:**
- `venue_slug` (required): The venue's slug identifier

#### `update_venue`
Update venue information.

```
"Update kids-party-zone description to 'The best kids party venue in Athens'"
"Change the phone number for Birthday Palace"
```

**Parameters:**
- `venue_slug` (required): The venue's slug
- `name` (optional): New venue name
- `description` (optional): New description
- `phone` (optional): New phone number
- `email` (optional): New email
- `address` (optional): New address

#### `get_venue_statistics`
View statistics for your venues.

```
"Show me statistics for kids-party-zone"
"How is my venue performing this month?"
```

**Parameters:**
- `venue_slug` (optional): Specific venue or all venues
- `start_date` (optional): Start date
- `end_date` (optional): End date

#### `list_venue_spaces`
List all spaces within a venue.

```
"Show me the spaces in kids-party-zone"
"What rooms are available at Birthday Palace?"
```

**Parameters:**
- `venue_slug` (required): The venue's slug

#### `list_venue_services`
List all services offered by a venue.

```
"Show me services for kids-party-zone"
"What services do we offer?"
```

**Parameters:**
- `venue_slug` (required): The venue's slug

---

### Booking Management

#### `list_bookings`
List bookings for your venues.

```
"Show me today's bookings"
"List bookings for next week"
"Show pending bookings for kids-party-zone"
```

**Parameters:**
- `venue_slug` (optional): Filter by specific venue
- `start_date` (optional): Filter by date range
- `end_date` (optional): Filter by date range
- `status` (optional): Filter by status (pending, confirmed, cancelled, completed)
- `customer_email` (optional): Filter by customer
- `page` (optional): Page number
- `page_size` (optional): Results per page

**Example Response:**
```
Bookings for Kids Party Zone:
Total: 5 booking(s)

1. ✅ Booking #BK123
   📍 Venue: Kids Party Zone
   📅 Date: 2026-01-10
   🕐 Time: 14:00 - 17:00
   📋 Status: Confirmed
   💰 Total: €150

2. ⏳ Booking #BK124
   📍 Venue: Kids Party Zone
   📅 Date: 2026-01-11
   🕐 Time: 10:00 - 13:00
   📋 Status: Pending
   💰 Total: €120
```

#### `get_booking_details`
Get detailed information about a specific booking.

```
"Show me booking BK123"
"What are the details for booking BK124?"
```

**Parameters:**
- `booking_id` (required): The booking ID

#### `update_booking_status`
Update the status of a booking.

```
"Confirm booking BK124"
"Mark booking BK123 as completed"
"Cancel booking BK125"
```

**Parameters:**
- `booking_id` (required): The booking ID
- `status` (required): New status (confirmed, cancelled, completed, no_show)
- `reason` (optional): Reason for status change

#### `create_quick_booking`
Create a quick booking for walk-in customers.

```
"Create a booking for today at 2pm for 10 guests at kids-party-zone"
```

**Parameters:**
- `venue_slug` (required): The venue's slug
- `date` (required): Booking date
- `start_time` (required): Start time
- `end_time` (required): End time
- `guest_count` (required): Number of guests
- `customer_name` (required): Customer name
- `customer_phone` (required): Customer phone
- `customer_email` (optional): Customer email
- `space_id` (optional): Specific space
- `notes` (optional): Additional notes

#### `search_bookings`
Search for bookings by various criteria.

```
"Search for bookings by John Smith"
"Find bookings with more than 20 guests"
```

**Parameters:**
- `query` (required): Search query
- `venue_slug` (optional): Filter by venue

---

### Calendar & Availability

#### `get_calendar_events`
View calendar events including bookings, closures, and discounts.

```
"Show me the calendar for next week"
"What events do we have in January?"
```

**Parameters:**
- `venue_slug` (optional): Filter by venue
- `start_date` (optional): Start date
- `end_date` (optional): End date
- `event_type` (optional): Filter by type (booking, closure, discount)

#### `check_availability`
Check availability for a specific date.

```
"Is kids-party-zone available on January 15th?"
"Check availability for Saturday"
```

**Parameters:**
- `venue_slug` (required): The venue's slug
- `date` (required): Date to check
- `space_id` (optional): Specific space

**Example Response:**
```
Availability for kids-party-zone on 2026-01-15:
✅ Status: Available

Available Time Slots:
  • 10:00 - 13:00 (Main Hall)
  • 14:00 - 17:00 (Main Hall)
  • 10:00 - 18:00 (Garden Area)
```

#### `add_closure`
Add a closure period for your venue.

```
"Close kids-party-zone on January 20th for maintenance"
"Add a closure for New Year's Day"
```

**Parameters:**
- `venue_slug` (required): The venue's slug
- `start_date` (required): Closure start date
- `end_date` (required): Closure end date
- `reason` (optional): Reason for closure
- `space_id` (optional): Close specific space only

#### `list_discounts`
List active discounts for your venues.

```
"Show me active discounts"
"What promotions are running?"
```

**Parameters:**
- `venue_slug` (optional): Filter by venue
- `active_only` (optional): Show only active discounts

---

### Revenue & Statistics

#### `get_revenue`
View revenue reports for your venues.

```
"Show me revenue for this month"
"What's the revenue for kids-party-zone last week?"
```

**Parameters:**
- `venue_slug` (optional): Filter by venue
- `start_date` (optional): Start date
- `end_date` (optional): End date
- `period` (optional): Aggregation period (daily, weekly, monthly)

**Example Response:**
```
Revenue Report for Kids Party Zone:
📅 Period: January 2026

💰 Total Revenue: €4,500
📊 Bookings: 25
📈 Average per Booking: €180

Weekly Breakdown:
  Week 1: €1,200 (8 bookings)
  Week 2: €1,500 (9 bookings)
  Week 3: €1,800 (8 bookings)
```

#### `get_statistics`
Get comprehensive statistics for your venues.

```
"Show me statistics for this month"
"How are my venues performing?"
```

**Parameters:**
- `venue_slug` (optional): Filter by venue
- `start_date` (optional): Start date
- `end_date` (optional): End date

#### `analyze_venue_performance`
Get detailed performance analysis.

```
"Analyze performance for kids-party-zone"
"Compare my venue performance"
```

**Parameters:**
- `venue_slug` (optional): Specific venue or all
- `start_date` (optional): Start date
- `end_date` (optional): End date

---

### Notifications

#### `list_notifications`
View your notifications.

```
"Show me my notifications"
"Do I have any unread notifications?"
```

**Parameters:**
- `unread_only` (optional): Show only unread notifications
- `page` (optional): Page number
- `page_size` (optional): Results per page

#### `mark_notification_read`
Mark a notification as read.

```
"Mark notification N123 as read"
```

**Parameters:**
- `notification_id` (required): The notification ID

---

## Common Workflows

### Morning Check
```
1. "Show me today's bookings"
2. "Do I have any unread notifications?"
3. "Check if any bookings need confirmation"
```

### End of Day
```
1. "Show me today's completed bookings"
2. "What's today's revenue?"
3. "Mark completed bookings as done"
```

### Weekly Planning
```
1. "Show me the calendar for next week"
2. "Check availability for Saturday"
3. "What's the revenue forecast?"
```

### Handling a New Booking Request
```
1. "Check availability for January 15th at 2pm"
2. "Create a booking for 15 guests"
3. "Confirm the booking"
```

---

## Tips

- Use natural language dates: "today", "tomorrow", "next Saturday", "this weekend"
- Filter bookings by status to focus on pending ones
- Check notifications regularly for new booking requests
- Use the calendar view to plan ahead
- Monitor revenue trends to optimize pricing

