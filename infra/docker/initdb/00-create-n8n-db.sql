-- Runs once, on first Postgres init (empty data dir), against POSTGRES_DB.
-- The n8n service points DB_POSTGRESDB_DATABASE at "n8n", which Postgres does
-- not auto-create. Without this, n8n crash-loops on first boot.
-- Idempotent via \gexec so re-running by hand is safe.
SELECT 'CREATE DATABASE n8n'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'n8n')\gexec
