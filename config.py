"""
Configuration module for Korean-Japanese Learning GUI
Stores Naver Papago API credentials and application settings
"""

import os
from pathlib import Path

# Application root directory
APP_ROOT = Path(__file__).parent

# Database configuration
DB_PATH = APP_ROOT / "korean_learning.db"

# Naver Papago API configuration
# TODO: Set your own Client ID and Client Secret from https://developers.naver.com/
NAVER_CLIENT_ID = ""  # Set your Client ID here
NAVER_CLIENT_SECRET = ""  # Set your Client Secret here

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
