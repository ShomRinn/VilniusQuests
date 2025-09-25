#!/usr/bin/env python3
"""
Direct admin addition script for user ID 1956170809
"""

import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

def add_admin_direct():
    """Add user 1956170809 as admin directly."""
    
    # Get database URL from environment
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        print("❌ DATABASE_URL environment variable not set")
        print("💡 Make sure your .env file has DATABASE_URL set")
        return False
    
    try:
        # Create engine
        engine = create_engine(database_url)
        
        with engine.connect() as connection:
            # Check if user exists
            result = connection.execute(text("""
                SELECT telegram_id, username, first_name, is_admin 
                FROM users 
                WHERE telegram_id = 1956170809
            """))
            
            user = result.fetchone()
            
            if user:
                # User exists, update admin status
                print(f"👤 User found: {user.username} ({user.first_name})")
                print(f"🔍 Current admin status: {user.is_admin}")
                
                if user.is_admin:
                    print("✅ User is already an admin!")
                    return True
                
                # Update to admin
                connection.execute(text("""
                    UPDATE users 
                    SET is_admin = TRUE 
                    WHERE telegram_id = 1956170809
                """))
                connection.commit()
                
                print("✅ User promoted to admin successfully!")
                
            else:
                # User doesn't exist, create them as admin
                print("👤 User not found, creating new admin user...")
                
                connection.execute(text("""
                    INSERT INTO users (telegram_id, username, first_name, is_admin, created_at, updated_at)
                    VALUES (1956170809, 'ShomRinn', 'Heorhi', TRUE, NOW(), NOW())
                """))
                connection.commit()
                
                print("✅ New admin user created successfully!")
            
            # Verify the change
            result = connection.execute(text("""
                SELECT telegram_id, username, first_name, is_admin 
                FROM users 
                WHERE telegram_id = 1956170809
            """))
            
            user = result.fetchone()
            print(f"🔍 Verification: User {user.username} is admin: {user.is_admin}")
            
        return True
        
    except SQLAlchemyError as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Adding user 1956170809 as admin...")
    print("👤 User: @ShomRinn (Heorhi)")
    print("🌐 Language: English")
    print()
    
    success = add_admin_direct()
    
    if success:
        print()
        print("🎉 Admin addition completed successfully!")
        print("✅ User 1956170809 can now use admin commands")
        print("📋 Admin commands available:")
        print("   • /create_event")
        print("   • /create_session") 
        print("   • /publish_event")
        print("   • /session_start")
        print("   • /session_status")
    else:
        print()
        print("❌ Admin addition failed!")
        print("💡 Please check your database connection and try again")
    
    input("\nPress Enter to continue...")
