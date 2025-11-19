-- Initialize PostgreSQL database for BBPS microservice

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Set timezone
SET timezone = 'Asia/Kolkata';

-- Create database user (if not exists)
DO
$$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'bbpsuser') THEN
        CREATE ROLE bbpsuser WITH LOGIN PASSWORD 'changeme';
    END IF;
END
$$;

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE bbpsdb TO bbpsuser;
GRANT ALL ON SCHEMA public TO bbpsuser;

-- Create indexes for better performance (tables will be created by SQLAlchemy/Alembic)
-- This script just sets up the database environment
