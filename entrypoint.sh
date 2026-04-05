#!/bin/bash

# Wait for database if needed (handled by docker-compose healthcheck, but safe to keep)
echo "Starting Inventory AI Service..."

# Run database setup/migrations
echo "Initializing database..."
export PYTHONPATH=$PYTHONPATH:.
python3 test_setup.py

# Start application
echo "Starting FastAPI server..."
exec uvicorn src.main:app --host 0.0.0.0 --port 8000
