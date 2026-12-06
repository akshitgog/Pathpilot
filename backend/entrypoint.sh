#!/usr/bin/env sh
set -eu

echo "Running Alembic migrations..."
alembic upgrade head

echo "Running idempotent database seeders..."
python -m app.seeds.seed_runner

echo "Starting PathPilot API server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
