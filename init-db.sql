-- Initialize VilniusQuests Database
-- This script runs automatically when PostgreSQL container starts

-- Create extensions if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Grant all privileges to the user
GRANT ALL PRIVILEGES ON DATABASE vilniusquests TO vilniusquests_user;
GRANT ALL PRIVILEGES ON SCHEMA public TO vilniusquests_user;

-- Set default privileges for future objects
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO vilniusquests_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO vilniusquests_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON FUNCTIONS TO vilniusquests_user;

-- Create a simple test table to verify connection
CREATE TABLE IF NOT EXISTS connection_test (
    id SERIAL PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    message TEXT DEFAULT 'VilniusQuests database initialized successfully!'
);

INSERT INTO connection_test (message) VALUES ('Database ready for VilniusQuests bot!');

-- Log initialization
\echo 'VilniusQuests database initialization completed!'
