-- Fix tg_chat_id constraint to allow NULL values
-- This script updates the sessions table to allow NULL values for tg_chat_id

-- For PostgreSQL
ALTER TABLE sessions ALTER COLUMN tg_chat_id DROP NOT NULL;

-- For SQLite (if using SQLite)
-- ALTER TABLE sessions ALTER COLUMN tg_chat_id DROP NOT NULL;
