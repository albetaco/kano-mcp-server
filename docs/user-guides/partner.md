# Partner User Guide

## Overview

As a Partner, you provide services (like catering, entertainment, photography) to venues. Through the MCP server, you can manage your services, handle quote requests, and track your business.

## Available Tools

### Quote Request Management

#### `list_quote_requests`
List all quote requests you've received.

```
"Show me my quote requests"
"List pending quote requests"
"Show quote requests from last week"
```

**Parameters:**
- `status` (optional): Filter by status (pending, accepted, rejected, expired)
- `start_date` (optional): Filter by date range
- `end_date` (optional): Filter by date range
- `customer_email` (optional): Filter by customer
- `page` (optional): Page number
- `page_size` (optional): Results per page

**Example Response:**
```
Your Quote Requests:
Total: 3 pending request(s)

1. ⏳ Quote Request #QR123
   📅 Event Date: 2026-01-15
   👤 Customer: Maria S.
   📍 Venue: Kids Party Zone
   🎯 Service: Catering
   💰 Budget: €200-300
   Status: Pending

2. ⏳ Quote Request #QR124
   📅 Event Date: 2026-01-20
   👤 Customer: George P.
   📍 Venue: Birthday Palace
   🎯 Service: Photography
   Status: Pending
```

#### `get_quote_request_details`
Get detailed information about a specific quote request.

```
"Show me quote request QR123"
"What are the details for QR124?"
```

**Parameters:**
- `quote_request_id` (required): The quote request ID

**Example Response:**
```
Quote Request #QR123

📅 Event Date: 2026-01-15
🕐 Time: 14:00 - 17:00
👤 Customer: Maria Stavropoulou
📧 Email: maria@example.com
📞 Phone: +30 697 123 4567

📍 Venue: Kids Party Zone
🏠 Space: Main Hall

🎯 Requested Service: Catering
💰 Budget: €200-300
👥 Guests: 25

📝 Special Requirements:
"Need vegetarian options for 5 guests. Birthday cake included."

Status: ⏳ Pending
Created: 2026-01-05
```

#### `accept_quote_request`
Accept a quote request and provide your quote.

```
"Accept quote request QR123 with price 250 euros"
"Accept QR124 for 150 euros"
```

**Parameters:**
- `quote_request_id` (required): The quote request ID
- `price` (required): Your quoted price
- `message` (optional): Message to the customer
- `valid_until` (optional): Quote validity date

**Example Response:**
```
✅ Quote Request #QR123 Accepted

Your Quote:
  💰 Price: €250
  📅 Valid Until: 2026-01-10
  📝 Message: "Happy to provide catering for your event!"

The customer will be notified and can now proceed with booking.
```

#### `reject_quote_request`
Reject a quote request.

```
"Reject quote request QR125"
"Decline QR126 - not available on that date"
```

**Parameters:**
- `quote_request_id` (required): The quote request ID
- `reason` (optional): Reason for rejection

#### `get_quote_request_statistics`
View statistics about your quote requests.

```
"Show me my quote statistics"
"What's my acceptance rate?"
```

**Parameters:**
- `start_date` (optional): Start date
- `end_date` (optional): End date

**Example Response:**
```
Quote Request Statistics:
📅 Period: Last 30 days

📊 Total Requests: 15
✅ Accepted: 10 (67%)
❌ Rejected: 3 (20%)
⏳ Pending: 2 (13%)

💰 Total Quoted Value: €2,500
💵 Accepted Value: €1,800
📈 Average Quote: €180
```

---

### Service Management

#### `list_services`
List all your services.

```
"Show me my services"
"List active services"
```

**Parameters:**
- `active_only` (optional): Show only active services
- `category` (optional): Filter by category
- `page` (optional): Page number
- `page_size` (optional): Results per page

**Example Response:**
```
Your Services:
Total: 3 service(s)

1. 🍕 Kids Party Catering (Active)
   Category: Catering
   Price: €15 per person
   Description: Full catering for kids parties

2. 📸 Event Photography (Active)
   Category: Photography
   Price: €150 per event
   Description: Professional photography coverage

3. 🎪 Magic Show (Active)
   Category: Entertainment
   Price: €100 per show
   Description: 45-minute magic show for kids
```

#### `get_service_details`
Get detailed information about a specific service.

```
"Show me details for service SVC123"
```

**Parameters:**
- `service_id` (required): The service ID

#### `create_service`
Create a new service.

```
"Create a new catering service called 'Premium Buffet' for 25 euros per person"
```

**Parameters:**
- `name` (required): Service name
- `category` (required): Service category
- `description` (required): Service description
- `price` (required): Service price
- `price_type` (optional): Price type (per_person, per_event, per_hour)
- `duration_minutes` (optional): Service duration
- `active` (optional): Whether service is active (default: true)

**Example Response:**
```
✅ Service Created Successfully

📦 Service: Premium Buffet
🏷️ Category: Catering
💰 Price: €25 per person
📝 Description: Premium buffet service with hot and cold dishes

Your service is now visible to venues and customers.
```

#### `update_service`
Update an existing service.

```
"Update service SVC123 price to 30 euros"
"Change description for Premium Buffet"
"Deactivate service SVC124"
```

**Parameters:**
- `service_id` (required): The service ID
- `name` (optional): New name
- `description` (optional): New description
- `price` (optional): New price
- `active` (optional): Active status

#### `delete_service`
Delete a service.

```
"Delete service SVC125"
```

**Parameters:**
- `service_id` (required): The service ID
- `confirm` (required): Must be true to confirm deletion

---

### Notifications

#### `list_notifications`
View your notifications.

```
"Show me my notifications"
"Do I have any unread notifications?"
"Show notifications about quote requests"
```

**Parameters:**
- `unread_only` (optional): Show only unread notifications
- `notification_type` (optional): Filter by type (quote_request, booking, message, system)
- `page` (optional): Page number
- `page_size` (optional): Results per page

**Example Response:**
```
Your Notifications:
📬 3 unread notification(s)

1. 🔔 New Quote Request (Unread)
   "You received a new quote request for Catering"
   📅 2 hours ago

2. ✅ Quote Accepted (Unread)
   "Your quote for Photography was accepted"
   📅 Yesterday

3. 📝 System Message
   "Your service 'Magic Show' is popular this week!"
   📅 2 days ago
```

#### `mark_notification_read`
Mark a notification as read.

```
"Mark notification N123 as read"
"Mark all notifications as read"
```

**Parameters:**
- `notification_id` (required): The notification ID

---

## Common Workflows

### Responding to New Quote Requests
```
1. "Show me pending quote requests"
2. "Show me details for QR123"
3. "Accept quote request QR123 with price 200 euros"
```

### Managing Your Services
```
1. "Show me my services"
2. "Update catering service price to 20 euros per person"
3. "Create a new entertainment service"
```

### Weekly Review
```
1. "Show me quote statistics for this week"
2. "List accepted quotes"
3. "What's my conversion rate?"
```

### Handling Rejections
```
1. "Show me quote request QR125"
2. "Reject QR125 - I'm not available on that date"
```

---

## Tips

- Respond to quote requests quickly to increase acceptance rates
- Keep your service descriptions clear and detailed
- Update prices regularly to stay competitive
- Check notifications daily for new opportunities
- Use statistics to understand your busiest periods
- Deactivate services temporarily if you're fully booked

