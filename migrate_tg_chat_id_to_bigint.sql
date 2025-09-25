-- Migration script to change tg_chat_id columns from INTEGER to BIGINT
-- This fixes the issue with large negative Telegram chat IDs

-- Update sessions table
ALTER TABLE sessions ALTER COLUMN tg_chat_id TYPE BIGINT USING tg_chat_id::bigint;

-- Update teams table  
ALTER TABLE teams ALTER COLUMN tg_chat_id TYPE BIGINT USING tg_chat_id::bigint;

-- Log the migration
\echo 'Migration completed: tg_chat_id columns changed to BIGINT'
