"""
Translation module supporting multiple APIs
Supports DeepL, Google Translate, Naver Papago, and mock translation
"""

import requests
import json
from typing import Optional, Tuple
import config
from database import get_database

# Try to import optional translation libraries
try:
    import deepl
    DEEPL_AVAILABLE = True
except ImportError:
    DEEPL_AVAILABLE = False

try:
    from google.cloud import translate_v2 as translate
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False


class DeepLTranslator:
    """DeepL API translator"""
    
    def __init__(self):
        """Initialize DeepL translator"""
        self.api_key = config.DEEPL_API_KEY
        self.translator = None
        if self.api_key and DEEPL_AVAILABLE:
            try:
                self.translator = deepl.Translator(self.api_key)
            except Exception as e:
                print(f"DeepL initialization error: {e}")
    
    def is_configured(self) -> bool:
        return bool(self.api_key and self.translator)
    
    def translate(self, korean_text: str) -> Tuple[Optional[str], str]:
        """Translate Korean to Japanese using DeepL"""
        if not self.is_configured():
            return None, 'error_config'
        
        try:
            result = self.translator.translate_text(
                korean_text,
                source_lang="KO",
                target_lang="JA"
            )
            return result.text, 'success'
        except deepl.exceptions.AuthorizationException:
            return None, 'error_auth'
        except deepl.exceptions.QuotaExceededException:
            return None, 'error_quota'
        except Exception as e:
            print(f"DeepL translation error: {e}")
            return None, 'error_api'


class GoogleTranslator:
    """Google Translate API translator"""
    
    def __init__(self):
        """Initialize Google translator"""
        self.api_key = config.GOOGLE_API_KEY
        self.client = None
        if self.api_key and GOOGLE_AVAILABLE:
            try:
                self.client = translate.Client(api_key=self.api_key)
            except Exception as e:
                print(f"Google Translate initialization error: {e}")
    
    def is_configured(self) -> bool:
        return bool(self.api_key and self.client)
    
    def translate(self, korean_text: str) -> Tuple[Optional[str], str]:
        """Translate Korean to Japanese using Google Translate"""
        if not self.is_configured():
            return None, 'error_config'
        
        try:
            result = self.client.translate(
                korean_text,
                source_language='ko',
                target_language='ja'
            )
            return result['translatedText'], 'success'
        except Exception as e:
            print(f"Google Translate error: {e}")
            return None, 'error_api'


class NaverPapagoTranslator:
    """Naver Papago API translator (original)"""
    
    def __init__(self):
        """Initialize Naver translator"""
        self.client_id = config.NAVER_CLIENT_ID
        self.client_secret = config.NAVER_CLIENT_SECRET
        self.api_url = config.PAPAGO_API_URL
        self.timeout = config.API_TIMEOUT
    
    def is_configured(self) -> bool:
        return bool(self.client_id and self.client_secret)
    
    def translate(self, korean_text: str) -> Tuple[Optional[str], str]:
        """Translate Korean to Japanese using Naver Papago"""
        if not self.is_configured():
            return None, 'error_config'
        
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
                    return result['message']['result']['translatedText'], 'success'
            else:
                raise Exception(f"API returned status code: {response.status_code}")
        
        except requests.exceptions.Timeout:
            return None, 'error_timeout'
        except requests.exceptions.ConnectionError:
            return None, 'error_network'
        except Exception as e:
            print(f"Papago API error: {e}")
            raise


class MockTranslator:
    """Mock translator for testing without API"""
    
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


class MultiTranslator:
    """Multi-service translator with automatic fallback"""
    
    def __init__(self):
        """Initialize with all available translators"""
        self.translators = {
            'deepl': DeepLTranslator(),
            'google': GoogleTranslator(),
            'naver': NaverPapagoTranslator(),
            'mock': MockTranslator()
        }
        self.db = get_database() if config.ENABLE_TRANSLATION_CACHE else None
        self.preferred_service = config.TRANSLATION_SERVICE
    
    def translate(self, korean_text: str) -> Tuple[Optional[str], str]:
        """
        Translate Korean text to Japanese using preferred service with fallback
        
        Args:
            korean_text: Korean text to translate
        
        Returns:
            Tuple of (translation, status_message)
        """
        if not korean_text or not korean_text.strip():
            return '', 'error_empty'
        
        # Check cache first
        if config.ENABLE_TRANSLATION_CACHE:
            cached = self.db.get_cached_translation(korean_text)
            if cached:
                return cached, 'cached'
        
        # Try preferred service first
        if self.preferred_service in self.translators:
            translator = self.translators[self.preferred_service]
            if translator.is_configured():
                translation, status = translator.translate(korean_text)
                if translation:
                    # Cache successful translation
                    if config.ENABLE_TRANSLATION_CACHE:
                        self.db.cache_translation(korean_text, translation)
                    return translation, status
        
        # Fallback to other configured services
        fallback_order = ['deepl', 'google', 'naver', 'mock']
        for service_name in fallback_order:
            if service_name == self.preferred_service:
                continue  # Already tried
            
            translator = self.translators[service_name]
            if translator.is_configured():
                translation, status = translator.translate(korean_text)
                if translation:
                    # Cache successful translation
                    if config.ENABLE_TRANSLATION_CACHE:
                        self.db.cache_translation(korean_text, translation)
                    return translation, f'{service_name}_{status}'
        
        # All services failed
        return None, 'error_all_services'
    
    def get_available_services(self) -> dict:
        """Get status of all translation services"""
        return {
            service_name: translator.is_configured()
            for service_name, translator in self.translators.items()
        }
    
    def get_status_message(self, status: str) -> str:
        """Get human-readable status message"""
        status_messages = {
            'success': '翻訳完了',
            'cached': 'キャッシュから取得',
            'error_empty': '入力がありません',
            'error_config': 'APIが設定されていません',
            'error_timeout': 'API呼び出しがタイムアウトしました',
            'error_network': 'ネットワークエラー',
            'error_api': 'API エラー',
            'error_auth': '認証エラー',
            'error_quota': '使用制限超過',
            'error_all_services': 'すべての翻訳サービスが利用できません',
            'mock': 'モック翻訳を使用'
        }
        
        # Handle service-specific messages
        if '_' in status:
            service, base_status = status.split('_', 1)
            base_msg = status_messages.get(base_status, base_status)
            return f'{service.upper()}: {base_msg}'
        
        return status_messages.get(status, f'エラー: {status}')


# Global translator instance
_translator_instance = None

def get_translator() -> MultiTranslator:
    """Get or create global translator instance"""
    global _translator_instance
    if _translator_instance is None:
        _translator_instance = MultiTranslator()
    return _translator_instance

def translate_korean_to_japanese(korean_text: str) -> Tuple[Optional[str], str]:
    """Convenience function to translate Korean to Japanese"""
    translator = get_translator()
    return translator.translate(korean_text)

def translate_korean_word_to_japanese(korean_word: str) -> Tuple[Optional[str], str]:
    """Convenience function to translate Korean word to Japanese"""
    translator = get_translator()
    return translator.translate(korean_word)

def get_translation_status_message(status: str) -> str:
    """Get status message"""
    translator = get_translator()
    return translator.get_status_message(status)

def get_available_translation_services() -> dict:
    """Get available translation services"""
    translator = get_translator()
    return translator.get_available_services()
