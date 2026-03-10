"""
Configuration module for Korean-Japanese Learning GUI
Stores Naver Papago API credentials and application settings
"""

import os
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not installed. Using environment variables only.")

# Application root directory
APP_ROOT = Path(__file__).parent

# Database configuration
DB_PATH = APP_ROOT / "korean_learning.db"

# Naver Papago API configuration
# TODO: Set your own Client ID and Client Secret from https://developers.naver.com/
NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID", "")  # Set your Client ID here
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET", "")  # Set your Client Secret here

# DeepL API configuration (Alternative to Naver)
# Get your API key from https://www.deepl.com/pro-api
DEEPL_API_KEY = os.getenv("DEEPL_API_KEY", "")  # Set your DeepL API key here

# Google Translate API configuration (Alternative)
# Get your API key from https://cloud.google.com/translate
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")  # Set your Google API key here

# Translation service preference (choose one: 'deepl', 'google', 'naver', 'mock')
TRANSLATION_SERVICE = os.getenv("TRANSLATION_SERVICE", "mock")  # Default to mock if no API configured

# Naver Papago API endpoint
PAPAGO_API_URL = "https://openapi.naver.com/v1/papago/n2mt"

# Application window configuration
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700
WINDOW_TITLE = "Korean-Japanese Learning Tool"

# Font configuration
FONT_KOREAN = ("Arial", 14)
FONT_JAPANESE = ("Hiragino Maru Gothic Pro", 12)
FONT_LABEL = ("Arial", 10)
FONT_TABLE = ("Courier New", 10)

# Default encoding
DEFAULT_ENCODING = "utf-8"

# API timeout (seconds)
API_TIMEOUT = 10

# Cache settings
ENABLE_TRANSLATION_CACHE = True

def is_api_configured():
    """Check if Naver API credentials are configured"""
    return bool(NAVER_CLIENT_ID and NAVER_CLIENT_SECRET)

def get_config_status():
    """Get current configuration status"""
    return {
        "api_configured": is_api_configured(),
        "db_path": str(DB_PATH),
        "window_size": f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}"
    }
