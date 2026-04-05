#!/bin/bash

# Wait for database if needed (handled by docker-compose healthcheck, but safe to keep)
echo "Starting Inventory AI Service..."

# Run database setup/migrations using uv
echo "Initializing database..."
uv run python3 test_setup.py

# Start application using uv
echo "Starting FastAPI server..."
exec uv run uvicorn src.main:app --host 0.0.0.0 --port 8080
