#!/bin/bash
set -e

echo "Starting Telegram Bot..."

# Wait for PostgreSQL to be ready
echo "Waiting for PostgreSQL..."
until python -c "from sqlalchemy import create_engine; import os; create_engine(os.environ['DATABASE_URL']).connect()" 2>/dev/null; do
  echo "PostgreSQL is unavailable - sleeping"
  sleep 2
done

echo "PostgreSQL is up - running migrations"

# Run database migrations
cd /app/db/migrations
alembic upgrade head

echo "Migrations complete - starting bot"

# Return to app directory
cd /app

# Execute the main command
exec "$@"
