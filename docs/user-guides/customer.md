# Customer User Guide

## Overview

As a customer you can find a venue, check when it is free, read your own bookings, ask for a booking to be cancelled and change your profile.

You make a booking on the KanoParty site. Each answer about a venue has the link to its page.

## What is not shown

- A venue's address, phone and website. The exception is a venue that takes bookings by phone only: its booking number is shown.
- How many other guests are booked in a time slot.
- Another user's bookings.

## Tools

### Find a venue

#### `customer_search_venues`

Search by text, by area, or both.

```
"Find playgrounds in Kifisia"
"Venues with a pool for 20 kids"
"A bar for an adult party of 40 in Athens"
```

**Parameters:**
- `query`: text to look for in venue names and keywords
- `area`: name of an area or municipality
- `guests`: guests the venue must fit, 1 to 500
- `audience`: `kids` (default) or `adults`
- `venue_types`, `amenities`: names from `list_venue_filters`
- `space_type`: one name from `list_venue_filters`

Give `query`, `area` or both. A search returns 10 venues at most.

**Example answer:**
```
Area matched: Kifisia (area).
Venues: showing 1. A search returns 10 at most.
1. **Party Palace** (slug: party-palace) | Playground | space from €100.00, child menu from €12.00 | takes bookings on the site | https://www.kanoparty.gr/venues/party-palace/
```

A venue is booked in one of three ways:

| Text in the answer | Meaning |
|---|---|
| takes bookings on the site | You book on the venue's page |
| takes quote requests only | You ask the venue for a quote on its page |
| takes bookings by phone only | You call the number in the answer |

#### `list_venue_filters`

Lists the venue types, space types, amenities, areas and municipalities that the search knows. The search matches a name as it is written there.

#### `customer_get_venue_details`

Describes one venue: description, age range, spaces with capacity and base fee, menus, services and how it is booked.

```
"Tell me about party-palace"
```

**Parameters:**
- `venue_slug` (required): the slug from the search

### Check availability

#### `check_venue_availability`

Says which spaces and time slots of a venue are free on a date.

```
"Is Party Palace free on 12 December for 10 kids and 15 adults?"
```

**Parameters:**
- `venue_slug` (required)
- `date` (required): YYYY-MM-DD or a phrase such as "tomorrow" or "next Saturday"
- `kids`, `adults`: the size of the party

**Example answer:**
```
**Party Palace** on 2026-12-12, for 10 children and 15 adults.
- Main Hall: open. Time slots: 10:00-13:00 does not fit; 17:00-20:00 fits.
- Garden: not available: closed on this date.
The party fits 1 time slot.
A booking is made on the site: https://www.kanoparty.gr/venues/party-palace/
```

A venue sets its own time slots. You cannot ask for another start time or duration.

Give the party size. Without it, "fits" means only that the slot still takes a party.

#### `check_multiple_venues_availability`

Compares up to 10 venues on one date. A venue fits only when one of its time slots fits the party.

```
"Which of party-palace, fun-factory and garden-house can take 25 kids on 12 December?"
```

### Your bookings

#### `list_my_bookings`

Lists your bookings and the bookings of parties that someone shared with you.

```
"Show my upcoming bookings"
"What did I book last year?"
```

**Parameters:**
- `when`: `upcoming` or `past`
- `status`: one state, for example `confirmed`
- `start_date`, `end_date`: a range of dates
- `venue_slug`: bookings at one venue
- `page`, `page_size`: paging

Each line shows the state as a label in your language and a code in brackets, for example `Επιβεβαιωμένη (confirmed)`.

A booking that was shared with you shows no price. Payment stays with the person who booked.

#### `customer_get_booking_details`

Shows one booking: state, venue and time, guests, price and deposit, menus and services, your note to the venue, the policy you accepted, and whether you can still ask for a cancellation.

**Parameters:**
- `booking_id` (required): the id from `list_my_bookings`

#### `request_booking_cancellation`

Asks for a booking to be cancelled.

This is a request. The venue or KanoParty staff confirm it afterwards. The request cancels nothing and refunds nothing.

```
"I need to cancel my booking at Party Palace, we moved away"
```

**Parameters:**
- `booking_id` (required)
- `reason` (required): why you want to cancel
- `confirm`: `true` sends the request

The first call sends nothing. It says what will be sent. The second call, with `confirm`, sends the request.

A request is refused when:

- the booking is already cancelled or rejected
- a cancellation was already asked for
- the booking is less than two days away

### Your profile

#### `get_profile`

Shows your name, email, phone, how complete your profile is and your roles.

#### `update_profile`

Changes your first name, last name or phone.

**Parameters:**
- `first_name`, `last_name`, `phone`: give at least one

You change your email in your account on the site.

## Common workflows

### Find a venue and book it

```
1. "Find playgrounds in Kifisia for 20 kids"
2. "Tell me about party-palace"
3. "Is party-palace free on 12 December for 20 kids and 15 adults?"
4. Open the venue's page from the answer and book there.
```

### Compare venues

```
1. "Which of party-palace, fun-factory and garden-house fit 20 kids on 12 December?"
2. "Tell me about the ones that fit"
```

### Ask for a cancellation

```
1. "Show my upcoming bookings"
2. "Show the booking at Party Palace"
3. "Ask to cancel it, we moved away"
4. Confirm when the assistant asks.
```

## Tips

- Dates can be written as YYYY-MM-DD or as a phrase such as "tomorrow", "next Saturday" or "12 December".
- Read `list_venue_filters` before a search that filters by type or amenity.
- Give the number of children and adults when you check availability.
