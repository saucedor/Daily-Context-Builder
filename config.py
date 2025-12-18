"""
Configuration module for Daily Context Builder.
Loads and validates environment variables required for API integrations.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)


class Config:
    """Configuration class to manage environment variables and settings."""
    
    # GitHub Configuration
    GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')
    GITHUB_USERNAME = os.getenv('GITHUB_USERNAME')
    
    # Anthropic Claude API Configuration
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
    
    # Google Calendar Configuration
    GOOGLE_CALENDAR_ENABLED = os.getenv('GOOGLE_CALENDAR_ENABLED', 'false').lower() == 'true'
    GOOGLE_CREDENTIALS_FILE = Path(__file__).parent / 'credentials.json'
    GOOGLE_TOKEN_FILE = Path(__file__).parent / 'token.json'
    
    # Application Settings
    DEFAULT_HOURS_LOOKBACK = 24
    CLAUDE_MODEL = 'claude-sonnet-4-20250514'  # Latest Claude model
    CLAUDE_MAX_TOKENS = 1024
    
    @classmethod
    def validate(cls):
        """
        Validate that all required environment variables are set.
        Raises SystemExit if any required variable is missing.
        """
        errors = []
        
        # Required fields
        if not cls.GITHUB_TOKEN:
            errors.append("❌ GITHUB_TOKEN is not set")
        if not cls.GITHUB_USERNAME:
            errors.append("❌ GITHUB_USERNAME is not set")
        if not cls.ANTHROPIC_API_KEY:
            errors.append("❌ ANTHROPIC_API_KEY is not set")
        
        # Optional but recommended warnings
        if cls.GOOGLE_CALENDAR_ENABLED and not cls.GOOGLE_CREDENTIALS_FILE.exists():
            print("⚠️  Warning: GOOGLE_CALENDAR_ENABLED is true but credentials.json not found")
            print(f"   Expected location: {cls.GOOGLE_CREDENTIALS_FILE}")
        
        if errors:
            print("\n🔴 Configuration Error - Missing required environment variables:\n")
            for error in errors:
                print(f"  {error}")
            print("\n💡 Solution:")
            print("  1. Copy .env.example to .env")
            print("  2. Fill in your actual API keys")
            print("  3. For help getting API keys, see README.md\n")
            sys.exit(1)
    
    @classmethod
    def display_config(cls):
        """Display current configuration (without exposing sensitive data)."""
        print("\n📋 Current Configuration:")
        print(f"  GitHub Username: {cls.GITHUB_USERNAME}")
        print(f"  GitHub Token: {'✓ Set' if cls.GITHUB_TOKEN else '✗ Not Set'}")
        print(f"  Anthropic API Key: {'✓ Set' if cls.ANTHROPIC_API_KEY else '✗ Not Set'}")
        print(f"  Google Calendar: {'✓ Enabled' if cls.GOOGLE_CALENDAR_ENABLED else '✗ Disabled'}")
        print(f"  Claude Model: {cls.CLAUDE_MODEL}")
        print(f"  Default Lookback: {cls.DEFAULT_HOURS_LOOKBACK} hours\n")


# Validate configuration on import
Config.validate()
