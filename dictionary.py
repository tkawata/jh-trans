"""
Hybrid dictionary system for Korean-Japanese translation
Combines local dictionary with API fallback for word explanations
"""

import json
from pathlib import Path
from typing import Optional, Dict, List
import sqlite3

# Sample Korean-Japanese dictionary entries (built-in)
KOREAN_JAPANESE_DICTIONARY = {
    '안녕하세요': {
        'meaning': 'こんにちは、お疲れ様です',
        'definition': '敬語の挨拶',
        'example': '안녕하세요! 잘 지내세요?'
    },
    '감사합니다': {
        'meaning': 'ありがとうございます',
        'definition': '敬語の感謝表現',
        'example': '도와주셔서 감사합니다.'
    },
    '고마워': {
        'meaning': 'ありがとう',
        'definition': '親友向けの感謝表現',
        'example': '너 정말 고마워!'
    },
    '안녕': {
        'meaning': 'さようなら、こんにちは',
        'definition': 'カジュアルな挨拶',
        'example': '잘 가! 안녕!'
    },
    '네': {
        'meaning': 'はい、そうです',
        'definition': 'はい/同意する表現',
        'example': '가시겠어요? 네, 좋습니다.'
    },
    '아니요': {
        'meaning': 'いいえ',
        'definition': 'いいえ/否定する表現',
        'example': '커피 마실래요? 아니요, 물을 원해요.'
    },
    '사랑해': {
        'meaning': '愛してる',
        'definition': 'カジュアルな愛情表現',
        'example': '너 사랑해!'
    },
    '미안해': {
        'meaning': 'ごめん',
        'definition': 'カジュアルな謝罪',
        'example': '미안해, 내 잘못이야.'
    },
    '아이': {
        'meaning': '赤ちゃん、愛する人',
        'definition': 'カテゴリー：名詞',
        'example': '아기야, 어디?'
    },
    '엄마': {
        'meaning': 'お母さん',
        'definition': 'カテゴリー：名詞',
        'example': '엄마, 집에 왔어요.'
    },
    '아빠': {
        'meaning': 'お父さん',
        'definition': 'カテゴリー：名詞',
        'example': '아빠가 일을 갔어요.'
    },
    '학교': {
        'meaning': '学校',
        'definition': 'カテゴリー：名詞',
        'example': '저는 학교에 간다.'
    },
    '책': {
        'meaning': '本',
        'definition': 'カテゴリー：名詞',
        'example': '책을 읽어요.'
    },
    '공부': {
        'meaning': '勉強',
        'definition': 'カテゴリー：名詞/動詞',
        'example': '매일 공부를 한다.'
    },
    '밥': {
        'meaning': 'ご飯、食事',
        'definition': 'カテゴリー：名詞',
        'example': '밥을 먹어요.'
    },
    '물': {
        'meaning': '水',
        'definition': 'カテゴリー：名詞',
        'example': '물을 마셔요.'
    },
    '좋다': {
        'meaning': '良い、好きだ',
        'definition': 'カテゴリー：形容詞',
        'example': '이 영화 좋아요.'
    },
    '나쁘다': {
        'meaning': '悪い',
        'definition': 'カテゴリー：形容詞',
        'example': '날씨가 나빠요.'
    },
    '크다': {
        'meaning': '大きい',
        'definition': 'カテゴリー：形容詞',
        'example': '집이 커요.'
    },
    '작다': {
        'meaning': '小さい',
        'definition': 'カテゴリー：形容詞',
        'example': '개가 작아요.'
    },
    '빠르다': {
        'meaning': '速い',
        'definition': 'カテゴリー：形容詞',
        'example': '차가 빨라요.'
    },
    '느리다': {
        'meaning': '遅い',
        'definition': 'カテゴリー：形容詞',
        'example': '버스가 느려요.'
    },
    '가다': {
        'meaning': '行く',
        'definition': 'カテゴリー：動詞',
        'example': '학교에 가요.'
    },
    '오다': {
        'meaning': '来る',
        'definition': 'カテゴリー：動詞',
        'example': '내일 올거야.'
    },
    '먹다': {
        'meaning': '食べる',
        'definition': 'カテゴリー：動詞',
        'example': '밥을 먹어요.'
    },
    '마시다': {
        'meaning': '飲む',
        'definition': 'カテゴリー：動詞',
        'example': '물을 마셔요.'
    },
    '자다': {
        'meaning': '寝る',
        'definition': 'カテゴリー：動詞',
        'example': '밤에 자요.'
    },
    '울다': {
        'meaning': '泣く',
        'definition': 'カテゴリー：動詞',
        'example': '아기가 울어요.'
    },
    '웃다': {
        'meaning': '笑う',
        'definition': 'カテゴリー：動詞',
        'example': '재미있어서 웃어요.'
    },
    '읽다': {
        'meaning': '読む',
        'definition': 'カテゴリー：動詞',
        'example': '책을 읽어요.'
    },
    '쓰다': {
        'meaning': '書く、使う',
        'definition': 'カテゴリー：動詞',
        'example': '편지를 써요.'
    },
    '듣다': {
        'meaning': '聞く',
        'definition': 'カテゴリー：動詞',
        'example': '음악을 들어요.'
    },
    '보다': {
        'meaning': '見る、〜してみる',
        'definition': 'カテゴリー：動詞',
        'example': '영화를 봐요.'
    },
    '하다': {
        'meaning': 'する',
        'definition': 'カテゴリー：動詞（多くの複合語の基になる）',
        'example': '공부를 해요.'
    },
    '있다': {
        'meaning': 'いる、ある',
        'definition': 'カテゴリー：動詞',
        'example': '개가 있어요.'
    },
    '없다': {
        'meaning': 'いない、ない',
        'definition': 'カテゴリー：動詞（있다の否定）',
        'example': '돈이 없어요.'
    },
    '이다': {
        'meaning': 'である（be動詞）',
        'definition': 'カテゴリー：助詞',
        'example': '저는 학생이에요.'
    },
    '아니다': {
        'meaning': 'ではない',
        'definition': 'カテゴリー：動詞（이다の否定）',
        'example': '저는 학생이 아니에요.'
    },
    '을': {
        'meaning': '〜を（目的語マーカー）',
        'definition': 'カテゴリー：助詞',
        'example': '밥을 먹어요.'
    },
    '이': {
        'meaning': '〜が（主語マーカー）',
        'definition': 'カテゴリー：助詞',
        'example': '고양이가 있어요.'
    },
    '는': {
        'meaning': '〜は（主語マーカー、対比）',
        'definition': 'カテゴリー：助詞',
        'example': '나는 학생이다.'
    },
    '에': {
        'meaning': '〜に（場所・時間マーカー）',
        'definition': 'カテゴリー：助詞',
        'example': '학교에 가요.'
    },
    '에서': {
        'meaning': '〜で（場所・原因マーカー）',
        'definition': 'カテゴリー：助詞',
        'example': '집에서 일해요.'
    },
}


class KoreanDictionary:
    """Hybrid Korean-Japanese dictionary"""
    
    def __init__(self, dict_file: Optional[Path] = None):
        """Initialize dictionary"""
        self.local_dict = KOREAN_JAPANESE_DICTIONARY.copy()
        self.dict_file = dict_file
        
        # Load custom dictionary if provided
        if dict_file and dict_file.exists():
            self._load_custom_dict(dict_file)
    
    def _load_custom_dict(self, dict_file: Path):
        """Load custom dictionary from JSON file"""
        try:
            with open(dict_file, 'r', encoding='utf-8') as f:
                custom_dict = json.load(f)
                self.local_dict.update(custom_dict)
        except Exception as e:
            print(f"Error loading custom dictionary: {e}")
    
    def get_word_info(self, korean_word: str, pos_tag: Optional[str] = None) -> Optional[Dict]:
        """
        Get word information from dictionary
        
        Args:
            korean_word: Korean word to look up
            pos_tag: POS tag (optional, for future API calls)
        
        Returns:
            Dictionary with meaning, definition, example; None if not found
        """
        # Exact match
        if korean_word in self.local_dict:
            entry = self.local_dict[korean_word]
            return {
                'korean_word': korean_word,
                'meaning': entry.get('meaning', ''),
                'definition': entry.get('definition', ''),
                'example': entry.get('example', ''),
                'source': 'local'
            }
        
        # Fuzzy match (startswith)
        for key, value in self.local_dict.items():
            if key.startswith(korean_word) and len(korean_word) > 1:
                return {
                    'korean_word': key,
                    'meaning': value.get('meaning', ''),
                    'definition': value.get('definition', ''),
                    'example': value.get('example', ''),
                    'source': 'local_fuzzy'
                }
        
        # API fallback for unknown words
        try:
            from translator import translate_korean_word_to_japanese
            translation, status = translate_korean_word_to_japanese(korean_word)
            if translation and status == 'success':
                return {
                    'korean_word': korean_word,
                    'meaning': translation,
                    'definition': 'API翻訳',
                    'example': '',
                    'source': 'api'
                }
        except Exception as e:
            print(f"API translation error for word '{korean_word}': {e}")
        
        # Not found
        return None
    
    def search_words(self, keyword: str, search_by: str = 'korean') -> List[Dict]:
        """
        Search dictionary
        
        Args:
            keyword: Search keyword
            search_by: 'korean' or 'japanese'
        
        Returns:
            List of matching entries
        """
        results = []
        keyword_lower = keyword.lower()
        
        for korean_word, entry in self.local_dict.items():
            if search_by == 'korean':
                if keyword_lower in korean_word or korean_word.startswith(keyword):
                    results.append({
                        'korean_word': korean_word,
                        'meaning': entry.get('meaning', ''),
                        'definition': entry.get('definition', ''),
                        'example': entry.get('example', '')
                    })
            elif search_by == 'japanese':
                meaning = entry.get('meaning', '').lower()
                if keyword_lower in meaning:
                    results.append({
                        'korean_word': korean_word,
                        'meaning': entry.get('meaning', ''),
                        'definition': entry.get('definition', ''),
                        'example': entry.get('example', '')
                    })
        
        return results
    
    def add_word(self, korean_word: str, meaning: str, definition: str = '', example: str = ''):
        """Add new word to dictionary"""
        self.local_dict[korean_word] = {
            'meaning': meaning,
            'definition': definition,
            'example': example
        }
    
    def get_dictionary_size(self) -> int:
        """Get number of words in dictionary"""
        return len(self.local_dict)
    
    def export_to_json(self, filepath: Path):
        """Export dictionary to JSON file"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.local_dict, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Error exporting dictionary: {e}")
            return False
    
    def get_all_words(self) -> List[str]:
        """Get all words in dictionary"""
        return list(self.local_dict.keys())


# Global dictionary instance
_dict_instance = None

def get_dictionary() -> KoreanDictionary:
    """Get or create global dictionary instance"""
    global _dict_instance
    if _dict_instance is None:
        _dict_instance = KoreanDictionary()
    return _dict_instance

def lookup_word(korean_word: str) -> Optional[Dict]:
    """Convenience function to look up a word"""
    return get_dictionary().get_word_info(korean_word)

def search_dictionary(keyword: str, by: str = 'korean') -> List[Dict]:
    """Convenience function to search dictionary"""
    return get_dictionary().search_words(keyword, by)
