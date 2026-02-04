#!/bin/bash
set -e

until pg_isready -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER"; do
  echo "Waiting for database ($DB_HOST)..."
  sleep 2
done

echo "Running migrations..."
uv run alembic upgrade head

echo "Starting app..."
exec "$@"
