# ReviewHub - Customer Review SaaS Platform

A complete customer review collection and management platform for small and medium businesses.

![ReviewHub](https://img.shields.io/badge/ReviewHub-v1.0.0-indigo)
![Python](https://img.shields.io/badge/python-3.11-blue)
![FastAPI](https://img.shields.io/badge/fastapi-0.115-green)
![React](https://img.shields.io/badge/react-18-61dafb)
![License](https://img.shields.io/badge/license-MIT-yellow)

## 🚀 Features

- **📝 Review Collection** — Website widget, email campaigns, CSV import, REST API
- **🤖 AI Sentiment Analysis** — Automatic sentiment detection via OpenAI
- **📊 Analytics Dashboard** — Real-time trends, sentiment breakdown, source analytics
- **🎨 Review Widgets** — Inline, carousel, grid, badge display modes
- **🔗 Integrations** — Webhooks, Slack, Zapier, Shopify, WooCommerce
- **👥 Team Management** — Multi-user roles (owner, admin, member, viewer)
- **💳 Billing** — Stripe subscriptions with free/starter/pro/enterprise tiers
- **📤 Export** — CSV/JSON export with filtering

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI, SQLAlchemy async, PostgreSQL |
| Frontend | React 18, Tailwind CSS, Recharts, Zustand |
| Widget | Vanilla JS (zero dependencies) |
| Auth | JWT + bcrypt |
| Billing | Stripe |
| Email | SendGrid |
| AI | OpenAI GPT-4o-mini |
| Deploy | Docker, docker-compose |

## 🏗 Architecture

```
[Browser] → [React SPA] → [FastAPI Backend] → [PostgreSQL]
                ↓                            ↓
         [Widget JS (embed)]          [Stripe API]
                                      [SendGrid API]
                                      [OpenAI API]
```

## 🚦 Quick Start

### Docker (Recommended)

```bash
git clone https://github.com/nightowl-dev/reviewhub.git
cd reviewhub
cp .env.example .env
# Edit .env with your credentials
docker-compose up -d
```

### Manual Setup

```bash
# Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

## 📖 Documentation

- [API Reference](docs/API.md)
- [Architecture](docs/ARCHITECTURE.md)

## 📄 License

MIT
