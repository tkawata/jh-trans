"""
Korean morphological analysis module
Uses KoNLPy Komoran for Korean text analysis
"""

from typing import List, Tuple, Optional
from collections import defaultdict

try:
    from konlpy.tag import Komoran
    KOMORAN_AVAILABLE = True
except ImportError:
    KOMORAN_AVAILABLE = False
    print("Warning: KoNLPy not installed. Morphological analysis will be limited.")

# POS tag descriptions in Japanese
POS_DESCRIPTIONS = {
    'NNG': '名詞（一般）',
    'NNP': '名詞（固有）',
    'NNB': '名詞（接頭）',
    'NR': '名詞（数詞）',
    'NP': '名詞（代名詞）',
    
    'VV': '動詞',
    'VA': '形容詞',
    'VEP': '接尾辞（動詞）',
    'MM': '修飾詞',
    'MAG': '副詞',
    'MAJ': '連結副詞',
    
    'JKS': '格助詞（主語）',
    'JKC': '格助詞（目的語）',
    'JKG': '格助詞（属格）',
    'JKO': '格助詞（対象）',
    'JKB': '格助詞（場所）',
    'JKV': '格助詞（被動）',
    'JKQ': '格助詞（比較）',
    'JX': '助詞本説',
    'JKI': '格助詞（手段）',
    'JKM': '格助詞（時間）',
    
    'EP': '接尾辞',
    'EF': '終結語尾',
    'EC': '連結語尾',
    'ETN': '名詞化語尾',
    'ETM': '修飾形語尾',
    
    'XPN': '接頭辞（名詞）',
    'XSN': '接尾辞（名詞化）',
    'XSV': '接尾辞（動詞化）',
    'XSA': '接尾辞（形容詞化）',
    
    'XR': '接尾辞（連結）',
    'SF': '感動詞',
    'SE': '感動詞（外来）',
    'SS': '感動詞（記号）',
    'SP': '感動詞（標準）',
    
    'SO': '助词',
    'SW': '標点',
    'SH': '中国語',
    'SL': '外国語',
    'SN': '数字',
    
    'Z': '其他',
    'UN': '未知詞',
}

# Grammar type mapping for major particles and conjugations
GRAMMAR_TYPE_PATTERNS = {
    '이다': '〜である',
    '있다': '〜いる/〜ある',
    '하다': '〜する',
    '-습니다': '敬語（現在・肯定）',
    '-습니까': '敬語（疑問）',
    '-세요': '敬語（相手尊敬）',
    '-었-': '過去時制',
    '-겠-': '未来時制/推測',
    '을': '目的語マーカー',
    '을/를': '目的語マーカー',
    '이/가': '主語マーカー',
    '이/가': '主語マーカー',
    '에': '場所・時間マーカー',
    '와/과': '並列マーカー',
    '도': '包含マーカー',
}

class KoreanMorphAnalyzer:
    """Korean morphological analyzer using KoNLPy Komoran"""
    
    def __init__(self, use_komoran: bool = True):
        """Initialize the analyzer"""
        self.use_komoran = use_komoran and KOMORAN_AVAILABLE
        
        if self.use_komoran:
            try:
                self.komoran = Komoran()
            except Exception as e:
                print(f"Failed to initialize Komoran: {e}")
                self.use_komoran = False
        
        self.pos_descriptions = POS_DESCRIPTIONS
    
    def analyze(self, korean_text: str) -> List[Tuple[str, str, str, str]]:
        """
        Analyze Korean text and return word information
        
        Returns:
            List of tuples: (word, pos_tag, pos_description, grammar_type)
        """
        if not korean_text or not korean_text.strip():
            return []
        
        if not self.use_komoran:
            return self._fallback_analyze(korean_text)
        
        try:
            # Tokenize and get POS tags
            tokens = self.komoran.pos(korean_text)
            
            results = []
            for word, pos_tag in tokens:
                pos_desc = self.pos_descriptions.get(pos_tag, f'不明({pos_tag})')
                grammar_type = self._detect_grammar_type(word, pos_tag)
                results.append((word, pos_tag, pos_desc, grammar_type))
            
            return results
        except Exception as e:
            print(f"Error analyzing Korean text: {e}")
            return self._fallback_analyze(korean_text)
    
    def get_words_only(self, korean_text: str) -> List[str]:
        """Extract words from Korean text"""
        analysis = self.analyze(korean_text)
        return [word for word, _, _, _ in analysis]
    
    def get_particles(self, korean_text: str) -> List[Tuple[str, str]]:
        """Extract particles from Korean text"""
        analysis = self.analyze(korean_text)
        particles = []
        for word, pos_tag, _, _ in analysis:
            if pos_tag.startswith('JK'):  # Particles
                particles.append((word, pos_tag))
        return particles
    
    def _detect_grammar_type(self, word: str, pos_tag: str) -> str:
        """Detect grammar/conjugation type"""
        # If it's a particle (JK), describe it
        if pos_tag.startswith('JK'):
            particle_type = self._get_particle_type(pos_tag)
            return f'助詞 - {particle_type}'
        
        # If it's an ending (E), describe it
        if pos_tag.startswith('E'):
            ending_desc = self._get_ending_type(pos_tag)
            return f'語尾 - {ending_desc}'
        
        # Check for common patterns
        for pattern, description in GRAMMAR_TYPE_PATTERNS.items():
            if pattern in word:
                return description
        
        # Check POS tag
        if pos_tag.startswith('VV'):
            return '動詞'
        elif pos_tag.startswith('VA'):
            return '形容詞'
        elif pos_tag.startswith('NNG'):
            return '一般名詞'
        elif pos_tag.startswith('NNP'):
            return '固有名詞'
        
        return '—'
    
    def _get_particle_type(self, pos_tag: str) -> str:
        """Get particle type description"""
        particle_types = {
            'JKS': '主語（가/이）',
            'JKC': '目的語（을/를）',
            'JKG': '属格（의）',
            'JKO': '対象（를/을）',
            'JKB': '場所（에）',
            'JKV': '被動（에게）',
            'JX': '助詞本説',
            'JKI': '手段（로/으로）',
            'JKM': '時間'
        }
        return particle_types.get(pos_tag, '不明')
    
    def _get_ending_type(self, pos_tag: str) -> str:
        """Get ending type description"""
        ending_types = {
            'EF': '終結語尾',
            'EC': '連結語尾',
            'ETN': '名詞化語尾',
            'ETM': '修飾形語尾'
        }
        return ending_types.get(pos_tag, '不明')
    
    def _fallback_analyze(self, korean_text: str) -> List[Tuple[str, str, str, str]]:
        """Fallback analysis without Komoran (character-by-character)"""
        # This is a simple fallback when Komoran is not available
        # Just return the text split by spaces
        results = []
        words = korean_text.split()
        for word in words:
            if word:
                results.append((word, 'UN', '未知詞', '—'))
        return results
    
    def format_analysis_for_display(self, analysis: List[Tuple[str, str, str, str]]) -> List[dict]:
        """Format analysis results for GUI display"""
        formatted = []
        for word, pos_tag, pos_desc, grammar_type in analysis:
            formatted.append({
                'word': word,
                'pos_tag': pos_tag,
                'pos_description': pos_desc,
                'grammar_type': grammar_type
            })
        return formatted


# Global analyzer instance
_analyzer_instance = None

def get_analyzer() -> KoreanMorphAnalyzer:
    """Get or create global analyzer instance"""
    global _analyzer_instance
    if _analyzer_instance is None:
        _analyzer_instance = KoreanMorphAnalyzer()
    return _analyzer_instance

def analyze_korean(text: str) -> List[Tuple[str, str, str, str]]:
    """Convenience function to analyze Korean text"""
    return get_analyzer().analyze(text)
