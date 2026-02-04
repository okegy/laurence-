-- OmniFair PostgreSQL Setup Script
-- Run this as PostgreSQL superuser (postgres)

-- Create user if not exists
DO
$$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'omnifair') THEN
    CREATE ROLE omnifair WITH LOGIN PASSWORD 'omnifair_password';
    RAISE NOTICE 'User omnifair created';
  ELSE
    ALTER ROLE omnifair WITH PASSWORD 'omnifair_password';
    RAISE NOTICE 'User omnifair password updated';
  END IF;
END
$$;

-- Create database if not exists
SELECT 'CREATE DATABASE omnifair OWNER omnifair'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'omnifair')\gexec

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE omnifair TO omnifair;

\c omnifair

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO omnifair;
