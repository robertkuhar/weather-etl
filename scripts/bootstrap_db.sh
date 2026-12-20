#!/usr/bin/env bash
# Bootstrap a local Postgres for weather-etl.
# Run once as a Postgres superuser. Safe to re-run: existing objects are left alone.
set -euo pipefail

DB_NAME="${DB_NAME:-weather_etl}"
DB_ROLE="${DB_ROLE:-weather_etl}"

psql -v ON_ERROR_STOP=1 -d postgres <<SQL
SELECT 'CREATE ROLE ${DB_ROLE} LOGIN'
 WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '${DB_ROLE}')\gexec

SELECT 'CREATE DATABASE ${DB_NAME} OWNER ${DB_ROLE}'
 WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${DB_NAME}')\gexec
SQL

echo "Set a password for role ${DB_ROLE} (hashed client-side; not stored in this script):"
psql -d postgres -c "\\password ${DB_ROLE}"

echo "Done. Put the connection string in .env (see .env.example)."
