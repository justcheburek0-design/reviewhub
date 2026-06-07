#!/bin/bash
set -e

echo "=== ReviewHub Deployment ==="

# Build frontend
echo "Building frontend..."
cd frontend
npm ci
npm run build
cd ..

# Build and start containers
echo "Starting Docker containers..."
docker-compose -f docker-compose.yml build
docker-compose -f docker-compose.yml up -d

echo ""
echo "=== Deployment Complete ==="
echo "Application: http://localhost"
echo "API: http://localhost/api/v1"
echo "Docs: http://localhost/docs"
