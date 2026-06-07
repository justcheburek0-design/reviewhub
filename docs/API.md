# ReviewHub API Reference

## Authentication

All API endpoints require Bearer token authentication except public widget endpoints.

```
Authorization: Bearer <access_token>
```

### POST /api/v1/auth/register
Register a new user and create an organization.

Body:
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "securepass123",
  "organization_name": "My Company"
}
```

### POST /api/v1/auth/login
Login with email and password.

Body:
```json
{
  "email": "john@example.com",
  "password": "securepass123"
}
```

Returns: access_token, refresh_token, user object

### POST /api/v1/auth/refresh
Refresh access token using refresh token.

### GET /api/v1/auth/me
Get current user profile.

### POST /api/v1/auth/change-password
Change current user password.

## Reviews

### GET /api/v1/reviews
List reviews with filtering.

Query params:
- `page` (int, default 1)
- `page_size` (int, default 20)
- `rating` (int, 1-5)
- `status` (string: published, pending, hidden, flagged)
- `sentiment` (string: positive, neutral, negative)
- `source` (string)
- `search` (string)
- `date_from` (ISO date)
- `date_to` (ISO date)
- `sort_by` (string: created_at, rating)
- `sort_order` (string: asc, desc)

### POST /api/v1/reviews
Create a new review.

Body:
```json
{
  "author_name": "Customer Name",
  "author_email": "customer@email.com",
  "rating": 5,
  "title": "Great service",
  "content": "Detailed review text",
  "source": "widget"
}
```

### GET /api/v1/reviews/{id}
Get a single review by ID.

### PATCH /api/v1/reviews/{id}
Update a review.

### DELETE /api/v1/reviews/{id}
Delete a review.

### POST /api/v1/reviews/{id}/reply
Reply to a review.

### POST /api/v1/reviews/bulk-import
Import multiple reviews at once.

## Dashboard

### GET /api/v1/dashboard/stats
Get overview statistics.

### GET /api/v1/dashboard/trends
Get review trend data over time.

### GET /api/v1/dashboard/sentiment-breakdown
Get sentiment distribution.

### GET /api/v1/dashboard/source-breakdown
Get review source distribution.

## Widgets

### GET /api/v1/widgets
List all widgets.

### POST /api/v1/widgets
Create a widget.

### GET /api/v1/widgets/{id}
Get widget details.

### PATCH /api/v1/widgets/{id}
Update a widget.

### DELETE /api/v1/widgets/{id}
Delete a widget.

### GET /api/v1/widgets/{id}/embed-code
Get HTML embed code for a widget.

### GET /api/v1/widgets/{id}/public (Public)
Get public widget data for embedding.

## Billing

### GET /api/v1/billing/plans
List available subscription plans.

### POST /api/v1/billing/checkout
Create Stripe checkout session.

### POST /api/v1/billing/portal
Create Stripe customer portal session.

### GET /api/v1/billing/invoices
List invoices.

## Settings

### GET /api/v1/settings/organization
Get organization details.

### PATCH /api/v1/settings/organization
Update organization details.

### GET /api/v1/settings/members
List organization members.

### POST /api/v1/settings/members
Invite a member.

### DELETE /api/v1/settings/members/{id}
Remove a member.

## Webhooks

### POST /api/v1/webhooks/stripe (Stripe)
Stripe event webhook.

### POST /api/v1/webhooks/review (Public)
External review submission webhook.

## Integrations

### GET /api/v1/integrations
List integrations.

### POST /api/v1/integrations
Create integration.

### GET /api/v1/integrations/{id}
Get integration details.

### PATCH /api/v1/integrations/{id}
Update integration.

### DELETE /api/v1/integrations/{id}
Delete integration.

## Export

### GET /api/v1/export/reviews?format=csv
Export reviews as CSV or JSON.
