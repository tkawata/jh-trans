"""
Korean-Japanese Learning GUI Application
Main application using tkinter
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
from datetime import datetime
from typing import List, Tuple, Optional
import config
from database import get_database
from morphology import analyze_korean
from dictionary import get_dictionary, lookup_word
from translator import translate_korean_to_japanese, get_translation_status_message


class KoreanLearningGUI:
    """Main GUI application for Korean-Japanese learning"""
    
    def __init__(self, root: tk.Tk):
        """Initialize the main application"""
        self.root = root
        self.root.title(config.WINDOW_TITLE)
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        
        # Initialize database
        self.db = get_database()
        self.dictionary = get_dictionary()
        
        # Create UI
        self._create_menu()
        self._create_main_layout()
        
        # Status
        self.is_translating = False
    
    def _create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="ファイル", menu=file_menu)
        file_menu.add_command(label="終了", command=self.root.quit)
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="表示", menu=view_menu)
        view_menu.add_command(label="履歴を表示...", command=self._show_history)
        view_menu.add_command(label="お気に入りを表示...", command=self._show_favorites)
        view_menu.add_separator()
        view_menu.add_command(label="統計...", command=self._show_statistics)
        
        # Settings menu
        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="設定", menu=settings_menu)
        settings_menu.add_command(label="API設定...", command=self._show_api_settings)
        settings_menu.add_command(label="辞書...", command=self._show_dictionary)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="ヘルプ", menu=help_menu)
        help_menu.add_command(label="について...", command=self._show_about)
    
    def _create_main_layout(self):
        """Create main application layout"""
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel: Korean input
        left_frame = ttk.LabelFrame(main_frame, text="ハングル入力", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.korean_text = scrolledtext.ScrolledText(
            left_frame, height=20, width=30, font=config.FONT_KOREAN
        )
        self.korean_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Button frame
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.translate_btn = ttk.Button(
            button_frame, text="翻訳 & 解析", command=self._on_translate_click
        )
        self.translate_btn.pack(side=tk.LEFT, padx=2)
        
        clear_btn = ttk.Button(
            button_frame, text="クリア", command=self._clear_all
        )
        clear_btn.pack(side=tk.LEFT, padx=2)
        
        # Right panel: Split into two sections
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # Right-top: Japanese translation
        top_frame = ttk.LabelFrame(right_frame, text="日本語翻訳", padding=10)
        top_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=(0, 5))
        
        self.japanese_text = scrolledtext.ScrolledText(
            top_frame, height=10, width=35, font=config.FONT_JAPANESE, state=tk.DISABLED
        )
        self.japanese_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status label
        self.status_label = ttk.Label(top_frame, text="準備完了", relief=tk.SUNKEN)
        self.status_label.pack(fill=tk.X, padx=5, pady=2)
        
        # Right-bottom: Word analysis
        bottom_frame = ttk.LabelFrame(right_frame, text="単語解析", padding=10)
        bottom_frame.pack(fill=tk.BOTH, expand=True, padx=0)
        
        # Create treeview columns
        columns = ("単語", "品詞", "説明", "文法")
        self.analysis_tree = ttk.Treeview(
            bottom_frame, columns=columns, height=10, show="headings"
        )
        
        # Define column headings and widths
        self.analysis_tree.column("単語", width=80)
        self.analysis_tree.column("品詞", width=100)
        self.analysis_tree.column("説明", width=150)
        self.analysis_tree.column("文法", width=100)
        
        for col in columns:
            self.analysis_tree.heading(col, text=col)
        
        # Scrollbar for treeview
        scrollbar = ttk.Scrollbar(bottom_frame, orient=tk.VERTICAL, command=self.analysis_tree.yview)
        self.analysis_tree.configure(yscroll=scrollbar.set)
        
        self.analysis_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind right-click menu on treeview
        self.analysis_tree.bind("<Button-3>", self._on_word_right_click)
        self.analysis_tree.bind("<Double-1>", self._on_word_double_click)  # Double-click to open Kpedia
        self.analysis_tree.bind("<Motion>", self._on_tree_hover)  # Hover to highlight word in input text
        self.analysis_tree.bind("<Leave>", self._on_tree_leave)  # Clear highlight when mouse leaves
    
    def _on_translate_click(self):
        """Handle translate button click"""
        if self.is_translating:
            messagebox.showwarning("警告", "翻訳中です。お待ちください。")
            return
        
        korean_text = self.korean_text.get("1.0", tk.END).strip()
        if not korean_text:
            messagebox.showwarning("警告", "ハングルを入力してください。")
            return
        
        # Run translation in background thread
        self.is_translating = True
        self.translate_btn.config(state=tk.DISABLED)
        self.status_label.config(text="翻訳中...")
        
        thread = threading.Thread(target=self._translate_worker, args=(korean_text,))
        thread.daemon = True
        thread.start()
    
    def _translate_worker(self, korean_text: str):
        """Worker thread for translation"""
        try:
            # Translate
            translation, status = translate_korean_to_japanese(korean_text)
            
            # Get status message
            status_msg = get_translation_status_message(status)
            
            # Analyze morphology
            analysis = analyze_korean(korean_text)
            
            # Update UI in main thread
            self.root.after(0, self._update_translation_ui, korean_text, translation, status, analysis)
            
            # Save to history
            self.db.add_history(korean_text, translation)
        
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("エラー", str(e)))
        
        finally:
            self.is_translating = False
            self.root.after(0, lambda: self.translate_btn.config(state=tk.NORMAL))
    
    def _update_translation_ui(self, korean_text: str, translation: Optional[str], 
                               status: str, analysis: List[Tuple]):
        """Update UI with translation results"""
        # Update translation text
        self.japanese_text.config(state=tk.NORMAL)
        self.japanese_text.delete("1.0", tk.END)
        
        if translation:
            self.japanese_text.insert("1.0", translation)
        else:
            status_msg = get_translation_status_message(status)
            self.japanese_text.insert("1.0", f"[{status_msg}]")
        
        self.japanese_text.config(state=tk.DISABLED)
        
        # Update status
        status_msg = get_translation_status_message(status)
        self.status_label.config(text=status_msg)
        
        # Clear and update word analysis
        self._clear_analysis_tree()
        
        for word, pos_tag, pos_desc, grammar_type in analysis:
            # Look up word in dictionary
            word_info = lookup_word(word)
            
            if word_info:
                definition = word_info.get('definition', '')
                japanese = word_info.get('meaning', '')
            else:
                definition = '—'
                japanese = '—'
            
            self.analysis_tree.insert(
                "", tk.END,
                values=(word, pos_desc, definition, grammar_type)
            )
    
    def _clear_analysis_tree(self):
        """Clear all items from analysis tree"""
        for item in self.analysis_tree.get_children():
            self.analysis_tree.delete(item)
    
    def _clear_all(self):
        """Clear all input and output areas"""
        # Clear input text
        self.korean_text.delete("1.0", tk.END)
        
        # Clear translation text
        self.japanese_text.config(state=tk.NORMAL)
        self.japanese_text.delete("1.0", tk.END)
        self.japanese_text.config(state=tk.DISABLED)
        
        # Clear analysis tree
        self._clear_analysis_tree()
        
        # Reset status
        self.status_label.config(text="準備完了")
    
    def _on_word_right_click(self, event):
        """Handle right-click on word in analysis tree"""
        # Get selected item
        item = self.analysis_tree.selection()
        if not item:
            return
        
        values = self.analysis_tree.item(item, 'values')
        if not values:
            return
        
        word = values[0]
        
        # Create context menu
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(
            label="お気に入りに追加",
            command=lambda: self._add_to_favorites(word, values[1], values[2], values[3])
        )
        menu.add_command(
            label="詳細を表示",
            command=lambda: self._show_word_details(word)
        )
        
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
    
    def _on_word_double_click(self, event):
        """Handle double-click on word to open Kpedia search"""
        # Get selected item
        item = self.analysis_tree.selection()
        if not item:
            return
        
        values = self.analysis_tree.item(item, 'values')
        if not values:
            return
        
        word = values[0]
        
        # URL encode the word
        import urllib.parse
        encoded_word = urllib.parse.quote(word)
        url = f"https://www.kpedia.jp/s/1/{encoded_word}"
        
        # Open in default browser
        import webbrowser
        webbrowser.open(url)
    
    def _on_tree_hover(self, event):
        """Handle mouse hover on treeview item to highlight word in input text"""
        # Identify the item under the mouse
        item = self.analysis_tree.identify_row(event.y)
        if not item:
            return
        
        values = self.analysis_tree.item(item, 'values')
        if not values:
            return
        
        word = values[0]
        
        # Clear previous highlights
        self.korean_text.tag_remove("highlight", "1.0", tk.END)
        
        # Find and highlight the word in input text
        start = "1.0"
        while True:
            start = self.korean_text.search(word, start, stopindex=tk.END)
            if not start:
                break
            end = f"{start}+{len(word)}c"
            self.korean_text.tag_add("highlight", start, end)
            start = end
        
        # Configure highlight tag
        self.korean_text.tag_config("highlight", background="yellow")
    
    def _on_tree_leave(self, event):
        """Clear highlight when mouse leaves treeview"""
        self.korean_text.tag_remove("highlight", "1.0", tk.END)
    
    def _add_to_favorites(self, word: str, pos: str, meaning: str, grammar: str):
        """Add word to favorites"""
        if self.db.add_favorite(word, pos, meaning, grammar):
            messagebox.showinfo("成功", f"'{word}' をお気に入りに追加しました。")
        else:
            messagebox.showerror("エラー", "お気に入りへの追加に失敗しました。")
    
    def _show_word_details(self, word: str):
        """Show detailed information about a word"""
        word_info = lookup_word(word)
        
        if word_info:
            details = f"""単語: {word}
意味: {word_info.get('meaning', '—')}
説明: {word_info.get('definition', '—')}
例文: {word_info.get('example', '—')}"""
        else:
            details = f"単語: {word}\n辞書に見つかりません。"
        
        messagebox.showinfo("単語詳細", details)
    
    def _show_history(self):
        """Show history window"""
        history_window = tk.Toplevel(self.root)
        history_window.title("翻訳履歴")
        history_window.geometry("600x400")
        
        # Listbox for history
        frame = ttk.Frame(history_window, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # History list with scrollbar
        scrollbar = ttk.Scrollbar(frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        history_listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, font=config.FONT_LABEL)
        history_listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=history_listbox.yview)
        
        # Load history
        history = self.db.get_history(limit=100)
        for entry in history:
            korean = entry['korean_text'][:20].ljust(20)
            japanese = entry['japanese_translation'][:30] if entry['japanese_translation'] else '—'
            japanese = japanese[:30].ljust(30)
            timestamp = entry['timestamp'][:10]
            history_listbox.insert(tk.END, f"{korean} | {japanese} | {timestamp}")
    
    def _show_favorites(self):
        """Show favorites window"""
        favorites_window = tk.Toplevel(self.root)
        favorites_window.title("お気に入り")
        favorites_window.geometry("700x400")
        
        # Create treeview for favorites
        frame = ttk.Frame(favorites_window, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("単語", "品詞", "意味", "文法")
        favorites_tree = ttk.Treeview(favorites_window, columns=columns, show="headings")
        
        favorites_tree.column("単語", width=100)
        favorites_tree.column("品詞", width=100)
        favorites_tree.column("意味", width=200)
        favorites_tree.column("文法", width=150)
        
        for col in columns:
            favorites_tree.heading(col, text=col)
        
        favorites_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Load favorites
        favorites = self.db.get_favorites()
        for fav in favorites:
            favorites_tree.insert(
                "", tk.END,
                values=(
                    fav['korean_word'],
                    fav.get('pos', '—'),
                    fav.get('japanese_explanation', '—'),
                    fav.get('grammar_type', '—')
                )
            )
    
    def _show_statistics(self):
        """Show statistics window"""
        stats = self.db.get_statistics()
        
        message = f"""学習統計

総翻訳数: {stats['total_translations']}
お気に入り数: {stats['total_favorites']}
キャッシュ済み翻訳: {stats['cached_translations']}
辞書の単語数: {self.dictionary.get_dictionary_size()}"""
        
        messagebox.showinfo("統計", message)
    
    def _show_api_settings(self):
        """Show API settings window"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("API設定")
        settings_window.geometry("700x500")
        
        frame = ttk.Frame(settings_window, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Info about .env file
        info_frame = ttk.LabelFrame(frame, text=".envファイルについて", padding=10)
        info_frame.grid(row=0, column=0, columnspan=2, sticky=tk.W+tk.E, pady=(0, 10))
        
        info_text = """推奨: .envファイルを使用してください。
1. .env.example を .env にコピー
2. APIキーを設定
3. アプリケーションを再起動

直接入力も可能ですが、.envファイルの方が安全です。"""
        
        info_label = ttk.Label(info_frame, text=info_text, justify=tk.LEFT)
        info_label.pack(anchor=tk.W)
        
        # Service selection
        ttk.Label(frame, text="翻訳サービス:").grid(row=1, column=0, sticky=tk.W, pady=5)
        service_var = tk.StringVar(value=config.TRANSLATION_SERVICE)
        service_combo = ttk.Combobox(
            frame, textvariable=service_var, 
            values=['deepl', 'google', 'naver', 'mock'],
            state='readonly'
        )
        service_combo.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # DeepL API
        ttk.Label(frame, text="DeepL API Key:").grid(row=2, column=0, sticky=tk.W, pady=5)
        deepl_entry = ttk.Entry(frame, width=40)
        deepl_entry.grid(row=2, column=1, sticky=tk.W, pady=5)
        deepl_entry.insert(0, config.DEEPL_API_KEY)
        
        # Google API
        ttk.Label(frame, text="Google API Key:").grid(row=3, column=0, sticky=tk.W, pady=5)
        google_entry = ttk.Entry(frame, width=40)
        google_entry.grid(row=3, column=1, sticky=tk.W, pady=5)
        google_entry.insert(0, config.GOOGLE_API_KEY)
        
        # Naver API
        ttk.Label(frame, text="Naver Client ID:").grid(row=4, column=0, sticky=tk.W, pady=5)
        naver_id_entry = ttk.Entry(frame, width=40)
        naver_id_entry.grid(row=4, column=1, sticky=tk.W, pady=5)
        naver_id_entry.insert(0, config.NAVER_CLIENT_ID)
        
        ttk.Label(frame, text="Naver Client Secret:").grid(row=5, column=0, sticky=tk.W, pady=5)
        naver_secret_entry = ttk.Entry(frame, width=40, show="*")
        naver_secret_entry.grid(row=5, column=1, sticky=tk.W, pady=5)
        naver_secret_entry.insert(0, config.NAVER_CLIENT_SECRET)
        
        # Help text
        help_frame = ttk.LabelFrame(frame, text="API取得方法", padding=10)
        help_frame.grid(row=6, column=0, columnspan=2, sticky=tk.W+tk.E, pady=10)
        
        help_text = """• DeepL: https://www.deepl.com/pro-api (無料枠あり)
• Google: https://cloud.google.com/translate (無料枠あり)
• Naver: https://developers.naver.com/ (要申請)
• Mock: API不要、基本機能のみ"""
        
        help_label = ttk.Label(help_frame, text=help_text, justify=tk.LEFT)
        help_label.pack(anchor=tk.W)
        
        # Status display
        status_frame = ttk.LabelFrame(frame, text="サービス状態", padding=10)
        status_frame.grid(row=7, column=0, columnspan=2, sticky=tk.W+tk.E, pady=5)
        
        status_text = tk.Text(status_frame, height=4, width=50, state=tk.DISABLED)
        status_text.pack(fill=tk.X)
        
        def update_status():
            """Update service status display"""
            from translator import get_available_translation_services
            services = get_available_translation_services()
            
            status_text.config(state=tk.NORMAL)
            status_text.delete("1.0", tk.END)
            
            for service, configured in services.items():
                status = "✓ 設定済み" if configured else "✗ 未設定"
                status_text.insert(tk.END, f"{service.upper()}: {status}\n")
            
            status_text.config(state=tk.DISABLED)
        
        update_status()
        
        def save_settings():
            """Save API settings"""
            # Update config values
            config.TRANSLATION_SERVICE = service_var.get()
            config.DEEPL_API_KEY = deepl_entry.get()
            config.GOOGLE_API_KEY = google_entry.get()
            config.NAVER_CLIENT_ID = naver_id_entry.get()
            config.NAVER_CLIENT_SECRET = naver_secret_entry.get()
            
            # Update global translator instance
            import translator
            translator._translator_instance = None
            
            update_status()
            messagebox.showinfo("成功", "設定を保存しました。\n\n注意: .envファイルを使用することを推奨します。")
        
        save_btn = ttk.Button(frame, text="保存", command=save_settings)
        save_btn.grid(row=8, column=1, sticky=tk.E, pady=10)
    
    def _show_dictionary(self):
        """Show dictionary window"""
        dict_window = tk.Toplevel(self.root)
        dict_window.title("辞書ブラウザ")
        dict_window.geometry("600x400")
        
        frame = ttk.Frame(dict_window, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Search frame
        search_frame = ttk.Frame(frame)
        search_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(search_frame, text="検索:").pack(side=tk.LEFT, padx=5)
        search_entry = ttk.Entry(search_frame)
        search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # Results frame
        results_frame = ttk.Frame(frame)
        results_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Listbox for dictionary
        scrollbar = ttk.Scrollbar(results_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        dict_listbox = tk.Listbox(results_frame, yscrollcommand=scrollbar.set, font=config.FONT_LABEL)
        dict_listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=dict_listbox.yview)
        
        def search_dict(*args):
            dict_listbox.delete(0, tk.END)
            query = search_entry.get()
            
            if query:
                from dictionary import search_dictionary
                results = search_dictionary(query, 'korean')
                
                for result in results:
                    korean = result['korean_word']
                    meaning = result['meaning'][:30]
                    dict_listbox.insert(tk.END, f"{korean}: {meaning}")
        
        search_entry.bind("<KeyRelease>", search_dict)
        
        # Show all words initially
        search_dict()
    
    def _show_about(self):
        """Show about dialog"""
        about_text = """Korean-Japanese Learning GUI Tool
バージョン 1.0.0

ハングルの学習をサポートするツールです。
- 日本語への翻訳（Naver Papago API）
- 単語の形態素解析
- 学習履歴とお気に入り機能

開発: Python 3.x with tkinter"""
        
        messagebox.showinfo("について", about_text)


def main():
    """Main entry point"""
    root = tk.Tk()
    app = KoreanLearningGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
