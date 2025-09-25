#!/usr/bin/env python3
"""
Developer utility script to toggle admin status for users.
This is for development/testing only - NOT exposed as a bot command.
"""

import os
import sys
import argparse
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add the bot directory to the path so we can import models
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from bot.database.models import User

def main():
    """Main function to toggle admin status."""
    parser = argparse.ArgumentParser(description='Toggle admin status for a user')
    parser.add_argument('user_id', type=int, help='Telegram user ID')
    parser.add_argument('--on', action='store_true', help='Enable admin status')
    parser.add_argument('--off', action='store_true', help='Disable admin status')
    parser.add_argument('--status', action='store_true', help='Check current admin status')
    
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    # Get database URL
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        print("❌ Error: DATABASE_URL environment variable not found")
        print("Please set DATABASE_URL in your .env file")
        sys.exit(1)
    
    try:
        # Create database connection
        engine = create_engine(database_url, echo=False)
        SessionLocal = sessionmaker(bind=engine)
        
        with SessionLocal() as session:
            # Find or create user
            user = session.query(User).filter(User.user_id == args.user_id).first()
            
            if not user:
                print(f"❌ User {args.user_id} not found in database")
                print("The user must interact with the bot first to be created in the database")
                sys.exit(1)
            
            if args.status:
                # Just show current status
                status = "Admin" if user.is_admin else "Regular User"
                print(f"👤 User {args.user_id} ({user.username or 'No username'}): {status}")
                return
            
            if args.on and args.off:
                print("❌ Error: Cannot specify both --on and --off")
                sys.exit(1)
            
            if not args.on and not args.off:
                print("❌ Error: Must specify either --on or --off")
                sys.exit(1)
            
            # Update admin status
            new_status = args.on
            old_status = user.is_admin
            user.is_admin = new_status
            session.commit()
            
            status_text = "Admin" if new_status else "Regular User"
            print(f"✅ User {args.user_id} ({user.username or 'No username'}) is now: {status_text}")
            
            if old_status != new_status:
                print(f"   Changed from: {'Admin' if old_status else 'Regular User'}")
            else:
                print(f"   Status unchanged (was already {status_text})")
                
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
