-- Initialize OmniFair AI Database
-- This script runs when PostgreSQL container starts

-- Create extensions if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Set timezone
SET timezone = 'UTC';

-- Create database if it doesn't exist (handled by POSTGRES_DB env var)
-- The database 'omnifair' is automatically created by the postgres image