# ReviewHub Architecture

## System Overview

```
[Browser] → [React SPA] → [FastAPI Backend] → [PostgreSQL]
                ↓                            ↓
           [Widget JS]               [Stripe API]
           (embed on                 [SendGrid API]
            external sites)          [OpenAI API]
```

## Backend Structure

```
backend/
├── app/
│   ├── __init__.py          # FastAPI app factory
│   ├── core/                # Shared utilities
│   │   ├── config.py        # Settings (pydantic-settings)
│   │   ├── logging.py      # Loguru configuration
│   │   ├── security.py      # JWT, hashing
│   │   └── dependencies.py  # Auth dependencies
│   ├── models/              # SQLAlchemy models
│   │   ├── base.py          # Base class
│   │   ├── user.py          # User model
│   │   ├── organization.py  # Organization model
│   │   ├── review.py        # Review model
│   │   ├── widget.py        # Widget model
│   │   ├── integration.py   # Integration model
│   │   └── subscription.py  # Subscription models
│   ├── schemas/             # Pydantic schemas
│   ├── services/            # Business logic
│   │   ├── auth_service.py
│   │   ├── review_service.py
│   │   ├── analytics_service.py
│   │   ├── widget_service.py
│   │   ├── subscription_service.py
│   │   └── notification_service.py
│   ├── api/                 # Route handlers
│   │   ├── auth_router.py
│   │   ├── reviews_router.py
│   │   ├── dashboard_router.py
│   │   ├── widgets_router.py
│   │   ├── billing_router.py
│   │   ├── settings_router.py
│   │   ├── analytics_router.py
│   │   ├── webhook_router.py
│   │   ├── integrations_router.py
│   │   └── export_router.py
│   ├── middleware/            # Custom middleware
│   └── db/                   # Database session
├── tests/                    # Pytest test suite
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_reviews.py
│   └── test_dashboard.py
└── requirements.txt
```

## Frontend Structure

```
frontend/src/
├── components/
│   ├── layout/      # Sidebar, Header, DashboardLayout, AuthLayout
│   ├── ui/          # Button, Card, Badge, Modal, etc.
│   └── reviews/     # ReviewCard, ReviewForm
├── pages/           # Route pages
├── stores/          # Zustand state
├── services/        # API client
├── hooks/           # Custom hooks
└── utils/           # Helpers
```

## Data Model

- **User** → belongs to Organization
- **Organization** → has many Reviews, Widgets, Members, Integrations
- **Review** → belongs to Organization, has many Replies
- **Widget** → belongs to Organization
- **Integration** → belongs to Organization
- **Subscription** → belongs to Organization

## Security

- JWT access + refresh tokens (JWT + bcrypt)
- Organization-based RBAC (owner, admin, member, viewer)
- API key authentication for external integrations
- Webhook signature verification
- CORS configuration
- Rate limiting (recommended: add via nginx)
