#!/bin/bash

# OmniFair AI Backend Startup Script

echo "🚀 Starting OmniFair AI Backend..."

# Wait for database to be ready
echo "⏳ Waiting for database..."
python -c "
import time
import psycopg2
from app.core.config import settings

max_retries = 30
for i in range(max_retries):
    try:
        conn = psycopg2.connect(settings.DATABASE_URL)
        conn.close()
        print('✅ Database is ready!')
        break
    except psycopg2.OperationalError:
        if i == max_retries - 1:
            print('❌ Database connection failed')
            exit(1)
        print(f'⏳ Database not ready, retrying... ({i+1}/{max_retries})')
        time.sleep(2)
"

# Run database migrations
echo "📊 Running database migrations..."
alembic upgrade head

# Initialize database with sample data
echo "🌱 Seeding database..."
python -c "from app.db.init_db import init_db; init_db()"

# Start the FastAPI server
echo "🎯 Starting FastAPI server..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload