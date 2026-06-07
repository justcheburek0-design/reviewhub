#!/bin/bash
set -e

echo "=== ReviewHub Setup ==="

# Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file. Please edit with your configuration."
fi

echo "Backend setup complete."

# Frontend
cd ../frontend
npm install
echo "Frontend setup complete."

echo ""
echo "=== Setup Complete ==="
echo "To start backend: cd backend && uvicorn app:app --reload"
echo "To start frontend: cd frontend && npm run dev"
