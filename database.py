"""
Database module for Korean-Japanese Learning GUI
Manages SQLite database for translation history and favorites
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Optional
import config

class KoreanLearningDB:
    """SQLite database manager for Korean learning application"""
    
    def __init__(self, db_path: Optional[str] = None):
        """Initialize database connection"""
        self.db_path = db_path or config.DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database tables if they don't exist"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # History table: stores all translations
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                korean_text TEXT NOT NULL,
                japanese_translation TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                indexed BOOLEAN DEFAULT 0
            )
        ''')
        
        # Favorites table: user's favorite words
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                korean_word TEXT NOT NULL UNIQUE,
                pos TEXT,
                japanese_explanation TEXT,
                grammar_type TEXT,
                user_notes TEXT,
                added_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                review_count INTEGER DEFAULT 0
            )
        ''')
        
        # Translation cache table: cache API results
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS translation_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                korean_text TEXT NOT NULL UNIQUE,
                japanese_translation TEXT NOT NULL,
                cached_date DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Word analysis cache table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS word_analysis_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                korean_word TEXT NOT NULL,
                pos TEXT,
                japanese_meaning TEXT,
                grammar_info TEXT,
                cached_date DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # History methods
    def add_history(self, korean_text: str, japanese_translation: str = None) -> int:
        """Add translation to history"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO history (korean_text, japanese_translation)
            VALUES (?, ?)
        ''', (korean_text, japanese_translation))
        conn.commit()
        history_id = cursor.lastrowid
        conn.close()
        return history_id
    
    def get_history(self, limit: int = 50) -> List[dict]:
        """Get recent history entries"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, korean_text, japanese_translation, timestamp
            FROM history
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def search_history(self, query: str) -> List[dict]:
        """Search history by Korean text"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, korean_text, japanese_translation, timestamp
            FROM history
            WHERE korean_text LIKE ?
            ORDER BY timestamp DESC
        ''', (f'%{query}%',))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def delete_history(self, history_id: int) -> bool:
        """Delete history entry"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM history WHERE id = ?', (history_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    # Favorites methods
    def add_favorite(self, korean_word: str, pos: str = None, 
                     japanese_explanation: str = None, 
                     grammar_type: str = None,
                     user_notes: str = None) -> bool:
        """Add word to favorites"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO favorites 
                (korean_word, pos, japanese_explanation, grammar_type, user_notes)
                VALUES (?, ?, ?, ?, ?)
            ''', (korean_word, pos, japanese_explanation, grammar_type, user_notes))
            conn.commit()
            conn.close()
            return True
        except sqlite3.Error as e:
            print(f"Error adding favorite: {e}")
            return False
    
    def get_favorites(self) -> List[dict]:
        """Get all favorite words"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, korean_word, pos, japanese_explanation, grammar_type, 
                   user_notes, added_date, review_count
            FROM favorites
            ORDER BY added_date DESC
        ''')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def delete_favorite(self, korean_word: str) -> bool:
        """Delete word from favorites"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM favorites WHERE korean_word = ?', (korean_word,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    def increment_review_count(self, korean_word: str) -> bool:
        """Increment review count for word"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE favorites
            SET review_count = review_count + 1
            WHERE korean_word = ?
        ''', (korean_word,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    # Translation cache methods
    def get_cached_translation(self, korean_text: str) -> Optional[str]:
        """Get cached translation if exists"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT japanese_translation FROM translation_cache
            WHERE korean_text = ?
        ''', (korean_text,))
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else None
    
    def cache_translation(self, korean_text: str, japanese_translation: str) -> bool:
        """Cache translation result"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO translation_cache
                (korean_text, japanese_translation)
                VALUES (?, ?)
            ''', (korean_text, japanese_translation))
            conn.commit()
            conn.close()
            return True
        except sqlite3.Error as e:
            print(f"Error caching translation: {e}")
            return False
    
    # Statistics
    def get_statistics(self) -> dict:
        """Get learning statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM history')
        total_translations = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM favorites')
        total_favorites = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM translation_cache')
        cached_translations = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total_translations": total_translations,
            "total_favorites": total_favorites,
            "cached_translations": cached_translations
        }


# Global database instance
_db_instance = None

def get_database():
    """Get or create global database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = KoreanLearningDB()
    return _db_instance
