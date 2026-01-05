# Customer User Guide

## Overview

As a Customer, you can search for venues, check availability, manage your bookings, and update your profile through the MCP server.

## Available Tools

### Venue Discovery

#### `search_venues`
Search for venues by name, location, or features.

```
"Find venues in Athens"
"Search for kids party venues with a pool"
"Show me venues near Piraeus"
```

**Parameters:**
- `query` (required): Search query
- `location` (optional): Filter by location
- `capacity` (optional): Minimum capacity
- `venue_type` (optional): Type of venue

**Example Response:**
```
Search Results for "kids party venues in Athens":
Found 5 venue(s)

1. 🏠 Kids Party Zone
   📍 123 Fun Street, Athens
   ⭐ Rating: 4.8
   👥 Capacity: 50
   💰 From: €100

2. 🏠 Birthday Palace
   📍 456 Party Ave, Athens
   ⭐ Rating: 4.6
   👥 Capacity: 40
   💰 From: €80

3. 🏠 Fun Factory
   📍 789 Joy Road, Athens
   ⭐ Rating: 4.5
   👥 Capacity: 60
   💰 From: €120
```

#### `filter_venues`
Filter venues by specific criteria.

```
"Show venues for kids aged 5-10"
"Find venues with capacity for 30 guests"
"Filter venues with outdoor space"
```

**Parameters:**
- `age_range` (optional): Suitable age range
- `min_capacity` (optional): Minimum capacity
- `max_capacity` (optional): Maximum capacity
- `amenities` (optional): Required amenities
- `venue_type` (optional): Type of venue
- `price_range` (optional): Price range

#### `get_venue_details`
Get detailed information about a specific venue.

```
"Show me details for kids-party-zone"
"Tell me more about Birthday Palace"
```

**Parameters:**
- `venue_slug` (required): The venue's slug identifier

**Example Response:**
```
Kids Party Zone

📍 Address: 123 Fun Street, Athens
📞 Phone: +30 210 123 4567
📧 Email: info@kidspartyzone.gr
⭐ Rating: 4.8 (125 reviews)

📝 Description:
The ultimate kids party venue with indoor and outdoor spaces,
perfect for birthday parties and celebrations.

👥 Capacity: 50 guests
🎂 Age Range: 3-12 years

🏠 Available Spaces:
  • Main Hall (30 guests) - €100/event
  • Garden Area (20 guests) - €80/event
  • VIP Room (15 guests) - €120/event

🛎️ Services:
  • Catering - from €15/person
  • Photography - €150
  • Magic Show - €100
  • Face Painting - €50

📅 Check availability: check_venue_availability('kids-party-zone', 'your-date')
```

#### `get_venue_recommendations`
Get personalized venue recommendations.

```
"Recommend venues for a 7-year-old's birthday party"
"Suggest venues for 25 guests in Athens"
```

**Parameters:**
- `preferences` (optional): List of preferences
- `location` (optional): Preferred location
- `event_type` (optional): Type of event

---

### Availability Checking

#### `check_venue_availability`
Check if a venue is available on a specific date.

```
"Is kids-party-zone available on January 15th?"
"Check if Birthday Palace has availability next Saturday"
```

**Parameters:**
- `venue_slug` (required): The venue's slug
- `date` (required): Date to check (ISO format or natural language)
- `guest_count` (optional): Number of guests

**Example Response:**
```
Availability for kids-party-zone on 2026-01-15:
✅ Status: Available

Available Time Slots:
  • 10:00 - 13:00
  • 14:00 - 17:00
  • 18:00 - 21:00

Available Spaces:
  • Main Hall (capacity: 30, €100)
  • Garden Area (capacity: 20, €80)

💡 Tip: Book early as weekends fill up quickly!
```

#### `get_available_time_slots`
Get available time slots for a venue.

```
"Show me available slots at kids-party-zone on January 15th"
"What times are available at Birthday Palace next Saturday?"
```

**Parameters:**
- `venue_slug` (required): The venue's slug
- `date` (required): Date to check
- `space_id` (optional): Specific space
- `duration_hours` (optional): Required duration

#### `check_space_availability`
Check availability for a specific space within a venue.

```
"Is the Main Hall at kids-party-zone available on January 15th?"
"Check if the Garden is free on Saturday afternoon"
```

**Parameters:**
- `venue_slug` (required): The venue's slug
- `space_id` (required): The space ID
- `date` (required): Date to check
- `start_time` (optional): Desired start time
- `end_time` (optional): Desired end time

#### `check_multiple_venues_availability`
Check availability across multiple venues at once.

```
"Check availability for kids-party-zone and birthday-palace on January 15th"
"Which of these venues are available on Saturday?"
```

**Parameters:**
- `venue_slugs` (required): Comma-separated venue slugs (max 10)
- `date` (required): Date to check
- `guest_count` (optional): Number of guests

**Example Response:**
```
Availability Check for 2026-01-15:
Checked 3 venue(s)

✅ Available:
  • kids-party-zone (5 time slots)
  • fun-factory (3 time slots)

❌ Not Available:
  • birthday-palace (Fully booked)

Summary: 2 available, 1 unavailable
```

---

### Booking Management

#### `list_my_bookings`
View all your bookings.

```
"Show me my bookings"
"List my upcoming bookings"
"Show my past bookings"
```

**Parameters:**
- `status` (optional): Filter by status (confirmed, pending, cancelled, completed)
- `upcoming_only` (optional): Show only upcoming bookings
- `past_only` (optional): Show only past bookings
- `page` (optional): Page number
- `page_size` (optional): Results per page

**Example Response:**
```
Your Upcoming Bookings:
Total: 2 booking(s)

1. ✅ Booking #BK123
   📍 Venue: Kids Party Zone
   📅 Date: 2026-01-15
   🕐 Time: 14:00 - 17:00
   📋 Status: Confirmed
   💰 Total: €180

2. ⏳ Booking #BK124
   📍 Venue: Birthday Palace
   📅 Date: 2026-01-22
   🕐 Time: 11:00 - 14:00
   📋 Status: Pending Payment
   💰 Total: €150
```

#### `get_booking_details`
Get detailed information about a specific booking.

```
"Show me booking BK123"
"What are the details for my January booking?"
```

**Parameters:**
- `booking_id` (required): The booking ID

#### `cancel_booking`
Cancel a booking.

```
"Cancel booking BK125"
"I need to cancel my booking for January 22nd"
```

**Parameters:**
- `booking_id` (required): The booking ID
- `reason` (optional): Reason for cancellation
- `confirm` (required): Must be true to confirm

**Example Response:**
```
⚠️ Cancellation requires confirmation.

To cancel booking 'BK125', call cancel_booking again with confirm=True.
Note: Cancellation policies may apply. Check booking details for refund information.
```

#### `get_booking_history`
View your complete booking history.

```
"Show me my booking history"
"What venues have I booked before?"
"Show bookings from last year"
```

**Parameters:**
- `start_date` (optional): Start date
- `end_date` (optional): End date
- `venue_slug` (optional): Filter by venue
- `page` (optional): Page number

#### `get_booking_reminders`
Get reminders for upcoming bookings.

```
"Do I have any upcoming bookings?"
"Remind me about my next booking"
```

**Example Response:**
```
📅 Upcoming Booking Reminders

🔔 Kids Party Zone
   📅 2026-01-15
   🕐 14:00
   ⚡ In 3 days
   🔗 Details: get_booking_details('BK123')

🔔 Birthday Palace
   📅 2026-01-22
   🕐 11:00
   ⚠️ Payment pending - complete your booking
   📆 In 10 days
```

---

### Profile Management

#### `get_profile`
View your profile information.

```
"Show me my profile"
"What's my account information?"
```

**Example Response:**
```
Your Profile

👤 Name: Maria Stavropoulou
📧 Email: maria@example.com
📞 Phone: +30 697 123 4567
🏷️ Account Type: Customer

👨‍👩‍👧‍👦 Family:
  • Sophia (7 years)
  • Nikos (5 years)

📅 Member since: 2024-03-15
```

#### `update_profile`
Update your profile information.

```
"Update my phone number to +30 698 765 4321"
"Change my email to newemail@example.com"
```

**Parameters:**
- `first_name` (optional): New first name
- `last_name` (optional): New last name
- `phone` (optional): New phone number
- `email` (optional): New email address

#### `get_account_settings`
View your account settings.

```
"Show me my account settings"
"What are my notification preferences?"
```

---

### Support & Information

#### `get_faq_answers`
Get answers to frequently asked questions.

```
"How do I cancel a booking?"
"What's the refund policy?"
"How do I contact support?"
```

**Parameters:**
- `query` (optional): Specific question
- `category` (optional): Category (bookings, payments, account)

#### `get_contact_information`
Get platform contact information.

```
"How can I contact support?"
"What's the customer service number?"
```

#### `get_platform_information`
Get platform policies and information.

```
"Show me the terms of service"
"What's the privacy policy?"
```

**Parameters:**
- `info_type` (optional): Type (terms, privacy, about)

---

## Common Workflows

### Finding and Booking a Venue
```
1. "Search for kids party venues in Athens"
2. "Show me details for kids-party-zone"
3. "Check if kids-party-zone is available on January 15th"
4. "Book the 2pm slot"  # (via website after checking)
```

### Comparing Venues
```
1. "Check availability for kids-party-zone, birthday-palace, and fun-factory on January 15th"
2. "Show me details for the available ones"
3. "Compare prices and capacity"
```

### Managing Upcoming Events
```
1. "Show me my upcoming bookings"
2. "Get booking reminders"
3. "Show details for my next booking"
```

### Last-Minute Changes
```
1. "Show me booking BK123"
2. "Can I cancel this booking?"
3. "Cancel booking BK123" (with confirm=True)
```

---

## Tips

- Use natural language dates: "next Saturday", "January 15th", "this weekend"
- Check multiple venues at once to save time
- Book popular venues early, especially for weekends
- Set up your profile with family information for faster bookings
- Check booking reminders regularly
- Read venue details carefully for included services and policies

