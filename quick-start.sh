#!/bin/bash
set -e

# Visa Assistant Bot - Quick Start Script
# This script helps you set up and deploy the bot quickly

echo "========================================="
echo "  Visa Assistant Bot - Quick Start"
echo "========================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed"
    echo "Please install Docker first: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not installed"
    echo "Please install Docker Compose plugin"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env file and add your credentials:"
    echo "   - TELEGRAM_BOT_TOKEN (get from @BotFather)"
    echo "   - POSTGRES_PASSWORD (create a secure password)"
    echo "   - REDIS_PASSWORD (create a secure password)"
    echo "   - ENCRYPTION_KEY (generate with: python -c \"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\")"
    echo "   - CAPTCHA_API_KEY (optional, from 2captcha.com)"
    echo ""
    read -p "Press Enter after you've edited .env file..."
else
    echo "✅ .env file exists"
fi

echo ""
echo "🔨 Building Docker images (this may take a few minutes)..."
docker compose build

echo ""
echo "🚀 Starting services..."
docker compose up -d

echo ""
echo "⏳ Waiting for services to be healthy..."
sleep 10

# Check service health
echo ""
echo "🔍 Checking service health..."
docker compose ps

echo ""
echo "📊 Service Status:"
echo ""

# Check PostgreSQL
if docker compose exec -T postgres pg_isready -U visabot &> /dev/null; then
    echo "✅ PostgreSQL: Running"
else
    echo "❌ PostgreSQL: Not ready"
fi

# Check Redis
if docker compose exec -T redis redis-cli ping &> /dev/null; then
    echo "✅ Redis: Running"
else
    echo "❌ Redis: Not ready"
fi

# Check eVisa API
if curl -s http://localhost:8000/health/ready &> /dev/null; then
    echo "✅ eVisa API: Running"
else
    echo "⚠️  eVisa API: Starting (may take a minute)"
fi

# Check Telegram Bot
if docker compose ps telegram-bot | grep -q "Up"; then
    echo "✅ Telegram Bot: Running"
else
    echo "❌ Telegram Bot: Not running"
fi

# Check Scheduler
if docker compose ps scheduler | grep -q "Up"; then
    echo "✅ Scheduler: Running"
else
    echo "❌ Scheduler: Not running"
fi

echo ""
echo "========================================="
echo "  🎉 Deployment Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Open Telegram and find your bot"
echo "2. Send /start command to test"
echo "3. View logs: docker compose logs -f telegram-bot"
echo "4. Monitor services: docker compose ps"
echo ""
echo "Useful commands:"
echo "  - View logs: docker compose logs -f"
echo "  - Stop services: docker compose down"
echo "  - Restart: docker compose restart"
echo "  - See all commands: make help"
echo ""
echo "📖 Full documentation: See DEPLOYMENT.md"
echo ""
