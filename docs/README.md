# ReviewHub - Customer Review SaaS Platform

A complete customer review collection and management platform for small and medium businesses.

## Features

- **Review Collection** - Website widget, email campaigns, import, API
- **AI Sentiment Analysis** - Automatic sentiment detection
- **Dashboard** - Real-time analytics and trends Review Management - Reply, moderate, and organize
- **Widgets** - Inline, carousel, grid, badge display modes
- **Integrations** - Webhooks, Slack, Zapier, Shopify, WooCommerce
- **Team & Billing** - Multi-user roles, Stripe subscriptions

## Tech Stack

- Backend: FastAPI, SQLAlchemy async, PostgreSQL (asyncpg)
- Frontend: React 18, Tailwind CSS, Recharts
- Widget: Vanilla JS, zero dependencies
- Deployment: Docker, docker-compose

## Quick Start

```bash
# Clone and setup
git clone https://github.com/nightowl-dev/reviewhub.git
cd reviewhub

# Backend
cd backend
cp .env.example .env
pip install -r requirements.txt
alembic upgrade head
uvicorn app:app --reload

# Frontend
cd ../frontend
npm install
npm run dev

# Docker (all-in-one)
docker-compose up -d
```

## Environment Variables

See `.env.example` for all required variables.

Key variables:
- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT signing secret
- `SENDGRID_API_KEY` - Email delivery
- `STRIPE_SECRET_KEY` - Subscription billing
- `OPENAI_API_KEY` - AI sentiment analysis

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## License

MIT
