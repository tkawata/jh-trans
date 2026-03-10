"""
Translation module using Naver Papago API
Handles Korean to Japanese translation with caching and error handling
"""

import requests
import json
from typing import Optional, Tuple
import config
from database import get_database
import time

class NaverPapagoTranslator:
    """Korean-to-Japanese translator using Naver Papago API"""
    
    def __init__(self):
        """Initialize translator with API configuration"""
        self.client_id = config.NAVER_CLIENT_ID
        self.client_secret = config.NAVER_CLIENT_SECRET
        self.api_url = config.PAPAGO_API_URL
        self.timeout = config.API_TIMEOUT
        self.cache_enabled = config.ENABLE_TRANSLATION_CACHE
        self.db = get_database() if self.cache_enabled else None
    
    def is_configured(self) -> bool:
        """Check if API is properly configured"""
        return bool(self.client_id and self.client_secret)
    
    def translate(self, korean_text: str) -> Tuple[Optional[str], str]:
        """
        Translate Korean text to Japanese
        
        Args:
            korean_text: Korean text to translate
        
        Returns:
            Tuple of (translation, status_message)
            status_message can be: 'success', 'cached', 'error_api', 'error_config', 'error_network'
        """
        if not korean_text or not korean_text.strip():
            return '', 'error_empty'
        
        # Check cache first
        if self.cache_enabled:
            cached = self.db.get_cached_translation(korean_text)
            if cached:
                return cached, 'cached'
        
        # Check API configuration
        if not self.is_configured():
            return None, 'error_config'
        
        # Make API request
        try:
            translation = self._call_papago_api(korean_text)
            
            # Cache result
            if self.cache_enabled and translation:
                self.db.cache_translation(korean_text, translation)
            
            return translation, 'success'
        
        except requests.exceptions.Timeout:
            return None, 'error_timeout'
        except requests.exceptions.ConnectionError:
            return None, 'error_network'
        except Exception as e:
            print(f"Translation error: {e}")
            return None, 'error_api'
    
    def _call_papago_api(self, korean_text: str) -> Optional[str]:
        """
        Call Naver Papago API
        
        Args:
            korean_text: Text to translate
        
        Returns:
            Translated Japanese text or None if failed
        """
        headers = {
            'X-Naver-Client-Id': self.client_id,
            'X-Naver-Client-Secret': self.client_secret,
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'
        }
        
        data = {
            'source': 'ko',
            'target': 'ja',
            'text': korean_text
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                data=data,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                if 'message' in result and 'result' in result['message']:
                    return result['message']['result']['translatedText']
            else:
                raise Exception(f"API returned status code: {response.status_code}")
        
        except Exception as e:
            print(f"Papago API error: {e}")
            raise
    
    def get_status_message(self, status: str) -> str:
        """Get human-readable status message"""
        status_messages = {
            'success': '翻訳完了',
            'cached': 'キャッシュから取得',
            'error_empty': '入力がありません',
            'error_config': 'APIが設定されていません',
            'error_timeout': 'API呼び出しがタイムアウトしました',
            'error_network': 'ネットワークエラー',
            'error_api': 'API エラー'
        }
        return status_messages.get(status, 'エラー: ' + status)


class MockTranslator:
    """Mock translator for testing without API (fallback)"""
    
    def __init__(self):
        """Initialize mock translator"""
        self.sample_translations = {
            '안녕하세요': 'こんにちは',
            '감사합니다': 'ありがとうございます',
            '고마워': 'ありがとう',
            '미안해요': 'ごめんなさい',
            '좋아요': 'いいですね',
            '공부하고 있어요': '勉強しています',
            '한국어를 배우고 있어요': '韓国語を勉強しています',
        }
    
    def is_configured(self) -> bool:
        return True
    
    def translate(self, korean_text: str) -> Tuple[Optional[str], str]:
        """Mock translation"""
        if korean_text in self.sample_translations:
            return self.sample_translations[korean_text], 'success'
        
        # Fallback: Just return "翻訳: [text]"
        return f"翻訳: {korean_text}", 'mock'
    
    def get_status_message(self, status: str) -> str:
        return status


# Global translator instance
_translator_instance = None

def get_translator() -> NaverPapagoTranslator:
    """Get or create global translator instance"""
    global _translator_instance
    if _translator_instance is None:
        translator = NaverPapagoTranslator()
        # Fallback to mock if not configured
        if not translator.is_configured():
            print("Warning: Naver Papago API not configured. Using mock translator.")
            _translator_instance = MockTranslator()
        else:
            _translator_instance = translator
    return _translator_instance

def translate_korean_to_japanese(korean_text: str) -> Tuple[Optional[str], str]:
    """Convenience function to translate Korean to Japanese"""
    translator = get_translator()
    return translator.translate(korean_text)

def get_translation_status_message(status: str) -> str:
    """Get status message"""
    translator = get_translator()
    return translator.get_status_message(status)
