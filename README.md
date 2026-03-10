# Korean-Japanese Learning GUI Tool

ハングル（韓国語）の学習をサポートする、日本語話者向けのデスクトップアプリケーションです。

## 📋 概要

このツールは、入力されたハングルテキストを以下の方法で分析・解析します：

- **日本語翻訳**: Naver Papago API（または内蔵モック翻訳）を使用して、ハングルを日本語に翻訳
- **形態素解析**: KoNLPy（Komoran）を使用して、ハングルテキストを単語に分割
- **単語解説**: 各単語の品詞、説明、文法型（助詞・接尾辞など）を表示
- **学習管理**: 翻訳履歴とお気に入り単語をSQLiteデータベースで自動管理

## ✨ 主な機能

### 1. **リアルタイム翻訳と解析**
- ハングルテキストを入力して「翻訳 & 解析」ボタンをクリック
- 左パネル：ハングル入力エリア
- 右上パネル：日本語翻訳結果
- 右下パネル：単語分割・品詞・説明・文法型の表示

### 2. **インテリジェント辞書**
- 52語のハングル-日本語対訳辞書を内蔵
- 単語の詳細情報（意味、定義、使用例）を表示
- 辞書ブラウザで単語を検索・参照

### 3. **学習履歴とお気に入り**
- すべての翻訳が自動的に履歴に保存
- 単語をお気に入りに追加して後で復習可能
- 学習統計（翻訳数、お気に入り数など）を表示

### 4. **オフライン対応**
- Naver API未設定時はモック翻訳で基本機能を利用可能
- ローカルデータベースとオフライン辞書で動作

### 5. **メニューシステム**
- **表示**: 履歴、お気に入り、統計情報
- **設定**: Naver API認証情報設定、辞書ブラウザ
- **ヘルプ**: アプリケーション情報

## 🚀 インストール

### 必要な環境
- Python 3.7以上
- pip（Pythonパッケージマネージャー）
- Linux / macOS / Windows

### セットアップ手順

1. **リポジトリをクローン**
```bash
git clone <repository-url>
cd jh-trans
```

2. **依存ライブラリをインストール**
```bash
pip install -r requirements.txt
```

インストールされるライブラリ：
- `konlpy` - 韓国語自然言語処理ライブラリ（Komoran統合）
- `deepl` - DeepL APIクライアント
- `google-cloud-translate` - Google Translate APIクライアント
- `requests` - HTTP通信ライブラリ（Naver API用）
- `python-dotenv` - 環境変数管理

3. **環境変数設定**
```bash
# .env.example をコピーして .env を作成
cp .env.example .env

# .envファイルを編集してAPIキーを設定
nano .env  # または好みのエディタ
```

4. **アプリケーション起動**
```bash
python3 korean_learning_gui.py
```

## 💡 使用方法

### 基本的な流れ

1. **ハングルを入力**
   - 左パネルのテキストエリアに学習したいハングル文を入力
   - 例：「안녕하세요, 한국어를 배우고 있어요.」

2. **翻訳 & 解析を実行**
   - 「翻訳 & 解析」ボタンをクリック
   - 翻訳処理が自動的にバックグラウンドで実行

3. **結果を確認**
   - **右上**: 日本語翻訳が表示
   - **右下**: 単語ごとの品詞・説明・文法型が表示

4. **単語をお気に入りに追加**
   - 右下のテーブルで単語を右キックしてコンテキストメニューを表示
   - 「お気に入りに追加」をクリック

### メニュー操作

#### 表示メニュー
- **履歴を表示**: 过去の翻訳履歴を確認（最大100件）
- **お気に入りを表示**: 保存したお気に入り単語の一覧
- **統計**: 累計翻訳数、お気に入り数などを表示

#### 設定メニュー
- **API設定**: Naver Papago APIの認証情報を設定
- **辞書**: 辞書ブラウザでハングル-日本語対訳を検索

#### ヘルプメニュー
- **について**: アプリケーション情報を表示

## 🌐 翻訳API設定（複数選択可能）

このアプリケーションは、以下の翻訳APIをサポートしています：

### 1. **DeepL API** ⭐ **推奨**
- **品質**: 最高品質（BLEUスコア ~40）
- **料金**: 無料枠500,000文字/月、以降¥630/月 + ¥2,500/100万文字
- **取得方法**: https://www.deepl.com/pro-api
- **特徴**: 韓国語-日本語の文脈理解が優れている

### 2. **Google Translate API**
- **品質**: 高品質（BLEUスコア ~35-40）
- **料金**: 無料枠500,000文字/月、以降$20/100万文字
- **取得方法**: https://cloud.google.com/translate
- **特徴**: Google Cloud Platform統合、安定性が高い

### 3. **Naver Papago API**
- **品質**: 高品質（BLEUスコア ~35）
- **料金**: 要問い合わせ（制限あり）
- **取得方法**: https://developers.naver.com/
- **特徴**: 韓国企業提供、韓国語に特化

### 4. **Mock Translation**（デフォルト）
- **品質**: 基本単語のみ対応
- **料金**: 無料
- **特徴**: API不要、基本機能テスト用

## 💡 API設定方法

### 方法1: .envファイルを使用（推奨・安全）
```bash
# .env.example をコピー
cp .env.example .env

# .envファイルを編集
# TRANSLATION_SERVICE=deepl
# DEEPL_API_KEY=your_actual_api_key_here
```

**.envファイルの内容例**:
```env
# 翻訳サービス設定
TRANSLATION_SERVICE=deepl

# DeepL API
DEEPL_API_KEY=your_deepl_api_key_here

# Google API
GOOGLE_API_KEY=your_google_api_key_here

# Naver API
NAVER_CLIENT_ID=your_naver_client_id_here
NAVER_CLIENT_SECRET=your_naver_client_secret_here
```

### 方法2: GUIから設定
1. アプリケーション起動: `python3 korean_learning_gui.py`
2. メニュー → 設定 → API設定
3. 希望の翻訳サービスを選択
4. 各APIの認証情報を入力
5. 「保存」ボタンをクリック

### 方法3: 環境変数を使用
```bash
export DEEPL_API_KEY="your_api_key"
export TRANSLATION_SERVICE="deepl"
python3 korean_learning_gui.py
```

## 🔒 セキュリティ注意事項

- **.envファイルはGit管理から除外されています**
- APIキーを直接コードに書かないでください
- .envファイルは他人と共有しないでください
- GitHubにpushする際はAPIキーが含まれていないことを確認してください

## 🔄 自動フォールバックシステム

APIが設定されていない場合、またはAPI呼び出しに失敗した場合、以下の順序で自動的にフォールバックします：

1. **優先サービス**（TRANSLATION_SERVICEで指定）
2. **DeepL** → **Google** → **Naver** → **Mock**

これにより、常に何らかの翻訳結果が得られます。

## 📁 ファイル構成

```
jh-trans/
├── korean_learning_gui.py     # メインGUIアプリケーション
├── config.py                   # 設定・認証情報
├── database.py                 # SQLiteデータベース管理
├── morphology.py               # KoNLPy形態素解析モジュール
├── dictionary.py               # ハイブリッド辞書システム
├── translator.py               # 複数API翻訳統合
├── requirements.txt            # 依存ライブラリリスト
├── .env.example                # 環境変数設定例（テンプレート）
├── .env                        # 環境変数設定（ユーザー作成・Git除外）
├── .gitignore                  # Git除外ファイル設定
├── README.md                   # このファイル
├── korean_learning.db          # SQLiteデータベース（自動生成）
└── __pycache__/               # Pythonキャッシュ（自動生成）
```

## 🔧 モジュール説明

### config.py
- Naver API認証情報（プレースホルダー）
- ウィンドウサイズやフォント設定
- APIエンドポイント・タイムアウト設定

### database.py
- SQLiteデータベース管理
- テーブル：`history`（翻訳履歴）, `favorites`（お気に入り）, `translation_cache`（翻訳キャッシュ）
- 履歴取得・追加・削除、お気に入り管理、統計情報

### morphology.py
- KoNLPy Komoranエンジン統合
- ハングルテキストを単語に分割
- 各単語の品詞タグを取得
- 文法型・助詞タイプを検出

### dictionary.py
- 52語のハングル-日本語対訳辞書
- 単語検索・詳細情報取得
- JSON形式での辞書データ管理

### translator.py
- Naver Papago API連携
- ハングル→日本語翻訳
- エラーハンドリング・API失敗時のモック翻訳フォールバック
- 翻訳結果のSQLiteキャッシング

### korean_learning_gui.py
- tkinterベースのメインGUIアプリケーション
- マルチスレッド対応（API呼び出し時にUIが固まらない）
- 履歴・お気に入り・統計ウィンドウ
- 右キックによる単語メニュー

## 🛠️ トラブルシューティング

### 「Komoran not available」という警告が出る

**原因**: KoNLPyのKomoranが正常にセットアップされていない

**解決方法**:
```bash
# konlpyを再インストール
pip install --upgrade konlpy

# または、JPype1を確認
pip install --upgrade JPype1
```

### Naver API呼び出しでエラーが発生する

**チェックリスト**:
1. Client ID/Secretが正しく設定されているか確認
2. ネットワーク接続を確認
3. Naver Developers側でAPIが有効化されているか確認
4. APIの1日あたり呼び出し上限に達していないか確認

### データベース関連のエラー

**解決方法**:
```bash
# データベースファイルを削除して再初期化
rm korean_learning.db

# アプリケーションを再起動（新しいDBが自動生成される）
python3 korean_learning_gui.py
```

### tkinterが見つからないというエラー

**Linux（Ubuntu/Debian）**:
```bash
sudo apt-get install python3-tk
```

**macOS**:
```bash
# Homebrewでインストール
brew install python-tk@3.10
```

**Windows**:
- Python インストール時に「tcl/tk and IDLE」を選択してください

## 📊 データベース

### 自動保存される情報

1. **履歴（history テーブル）**
   - ハングルテキスト
   - 日本語翻訳
   - タイムスタンプ

2. **お気に入り（favorites テーブル）**
   - ハングル単語
   - 品詞
   - 日本語説明
   - 文法型
   - ユーザーメモ
   - 復習回数

3. **翻訳キャッシュ（translation_cache テーブル）**
   - ハングルテキスト
   - 日本語翻訳
   - キャッシュ日時

データベースファイルは `korean_learning.db` として自動生成されます。

## 🔐 プライバシーと安全性

- すべてのデータは **ローカルSQLiteデータベース** に保存
- Naver API設定情報は `config.py` に保存（パスワード同等の扱い）
- インターネット接続が必要なのはNaver API呼び出し時のみ

**推奨**: API認証情報は `.gitignore` に追加してバージョン管理から除外

```bash
echo "config.py" >> .gitignore
```

## 📝 サンプル使用例

### 例1: 基本あいさつの学習
1. 入力：「안녕하세요」
2. 翻訳：「こんにちは」
3. 分析：「안녕하세요」→ 名詞（固有）

### 例2: 完全な文の学習
1. 入力：「한국어를 배우고 있어요」
2. 翻訳：「韓国語を勉強しています」
3. 分析：
   - 한국어 → 名詞（固有）
   - 를 → 格助詞（対象）
   - 배우 → 動詞
   - 고 → 連結語尾
   - 있어요 → 終結語尾

## 🎓 学習のコツ

1. **毎日少しずつ**: 短いハングル文から始める
2. **お気に入り活用**: 復習したい単語を保存する
3. **文字起こし**: 聞いたハングルをテキスト化して翻訳
4. **例文収集**: 同じ単語でも異なる文脈で使用例を学ぶ
5. **統計確認**: 学習進度を定期的にチェック

## 🐛 バグ報告・改善提案

バグを発見したり機能を改善したい場合は、以下の情報を記録してください：

- **エラーメッセージ全文**
- **入力したハングルテキスト**
- **Python バージョン** (`python3 --version`)
- **OS情報** (`uname -a` / `ver`)
- **再現手順**

## 📄 ライセンス

このプロジェクトはMITライセンスの下で提供されています。

## 🙏 謝辞

- [KoNLPy](https://konlpy.org/) - 韓国語自然言語処理
- [Naver Papago](https://papago.naver.com/) - 高精度翻訳API
- [Python tkinter](https://docs.python.org/3/library/tkinter.html) - GUIフレームワーク

## 📞 サポート

質問や問題がある場合は、以下をご確認ください：

1. README.mdの「トラブルシューティング」セクション
2. `config.py` で各設定が正しいか確認
3. 依存ライブラリが正しくインストールされているか確認

---

**バージョン**: 1.0.0  
**最終更新**: 2026年3月10日  
**開発環境**: Python 3.7+, Linux/macOS/Windows
