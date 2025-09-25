#!/usr/bin/env python3
"""
Fix database constraint for tg_chat_id column in sessions table.
This script removes the NOT NULL constraint to allow NULL values.
"""

import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

def fix_tg_chat_id_constraint():
    """Fix the tg_chat_id constraint in the sessions table."""
    
    # Get database URL from environment
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        print("❌ DATABASE_URL environment variable not set")
        return False
    
    try:
        # Create engine
        engine = create_engine(database_url)
        
        with engine.connect() as connection:
            # Check if we're using PostgreSQL or SQLite
            if 'postgresql' in database_url:
                # PostgreSQL
                print("🔧 Fixing PostgreSQL constraint...")
                connection.execute(text("ALTER TABLE sessions ALTER COLUMN tg_chat_id DROP NOT NULL;"))
                print("✅ PostgreSQL constraint fixed successfully")
                
            elif 'sqlite' in database_url:
                # SQLite - need to recreate table
                print("🔧 Fixing SQLite constraint...")
                print("⚠️  SQLite requires table recreation - this may take a moment")
                
                # Create new table with correct schema
                connection.execute(text("""
                    CREATE TABLE sessions_new (
                        id INTEGER PRIMARY KEY,
                        event_version_id INTEGER NOT NULL,
                        tg_chat_id INTEGER,
                        name VARCHAR(255),
                        status VARCHAR(20) DEFAULT 'ready',
                        current_stage_index INTEGER DEFAULT 0,
                        settings JSON,
                        started_at TIMESTAMP,
                        finished_at TIMESTAMP,
                        paused_at TIMESTAMP,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (event_version_id) REFERENCES event_versions (id)
                    );
                """))
                
                # Copy data from old table
                connection.execute(text("""
                    INSERT INTO sessions_new 
                    SELECT * FROM sessions;
                """))
                
                # Drop old table and rename new one
                connection.execute(text("DROP TABLE sessions;"))
                connection.execute(text("ALTER TABLE sessions_new RENAME TO sessions;"))
                
                print("✅ SQLite constraint fixed successfully")
            
            else:
                print("❌ Unsupported database type")
                return False
        
        print("🎉 Database constraint fixed successfully!")
        return True
        
    except SQLAlchemyError as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Fixing tg_chat_id constraint in sessions table...")
    success = fix_tg_chat_id_constraint()
    
    if success:
        print("✅ Database constraint fix completed successfully!")
        sys.exit(0)
    else:
        print("❌ Database constraint fix failed!")
        sys.exit(1)
