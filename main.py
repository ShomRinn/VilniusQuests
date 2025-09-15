#!/usr/bin/env python3
"""
VilniusQuests - Main Application Entry Point
"""

import os
import sys
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file
load_dotenv()


def setup_logging():
    """Configure logging for the application."""
    import logging
    
    log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
    log_file = os.getenv('LOG_FILE', 'app.log')
    
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)


def load_config():
    """Load application configuration from environment variables."""
    config = {
        'app_name': os.getenv('APP_NAME', 'VilniusQuests'),
        'app_version': os.getenv('APP_VERSION', '1.0.0'),
        'debug': os.getenv('APP_DEBUG', 'False').lower() == 'true',
        'port': int(os.getenv('APP_PORT', 8000)),
        'database_url': os.getenv('DATABASE_URL', 'sqlite:///./vilniusquests.db'),
        'secret_key': os.getenv('SECRET_KEY', 'your-secret-key-here'),
        'api_key': os.getenv('API_KEY', 'your-api-key-here'),
    }
    return config


def main():
    """Main application entry point."""
    # Setup logging
    logger = setup_logging()
    
    # Load configuration
    config = load_config()
    
    logger.info(f"Starting {config['app_name']} v{config['app_version']}")
    logger.info(f"Debug mode: {config['debug']}")
    logger.info(f"Port: {config['port']}")
    
    # Check if .env file exists
    env_file = Path('.env')
    if not env_file.exists():
        logger.warning("No .env file found. Please copy env.example to .env and configure your settings.")
        print("\n⚠️  Setup Required:")
        print("1. Copy 'env.example' to '.env'")
        print("2. Edit '.env' with your actual configuration values")
        print("3. Run the application again")
        return 1
    
    # TODO: Add your application logic here
    print(f"\n🚀 {config['app_name']} is ready!")
    print(f"📊 Version: {config['app_version']}")
    print(f"🔧 Debug mode: {config['debug']}")
    print(f"🌐 Port: {config['port']}")
    
    # Example: Start a simple web server or bot
    if config['debug']:
        print("\n💡 Development mode - add your application logic in main.py")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
