# YTMDesktopPlayer (Rainmeter Skin)

![Preview](preview.png)

YouTube Music Desktop App (YTMDesktop) の再生情報を Rainmeter 上にリアルタイムで同期し、操作も行えるスキンです。

---

## 📌 機能概要 (Feature Overview)

- 🎵 **再生情報のリアルタイム同期**: 曲名、アーティスト名、カバーアートを表示します。
- 📜 **曲名スクロール**: 曲名が長く表示枠に収まらない場合、横スクロール表示します。
- 🎛️ **リモート操作**: スキン上のボタン（Dislike 👎、Previous ⏮、Play/Pause ⏯、Next ⏭、Like 👍）から YTMDesktop を操作できます。
- 💛 **Like/Dislike ステート表示**: 評価状態（Like/Dislike）に応じてボタンのカラーが変化します。
- 🔌 **接続状態の自動検知**: YTMDesktop 未起動時や終了時は自動的に接続待機状態になり、デフォルトカバーと「未起動」ステータスを表示します。
- 🚀 **ワンクリック起動**: カバーアートをクリックして YTMDesktop を起動できます。

---

## 🛠 導入手順 (Setup Instructions)

### 1. 前提条件の確認
1. **Rainmeter**: インストール済みであること。
2. **Python 3**: インストール済みで、環境変数 `PATH` に追加されていること。
   - `requests` ライブラリのインストールが必要です：
     ```bash
     pip install requests
     ```
3. **YouTube Music Desktop App (YTMDesktop)**:
   - 設定 > **Integrations** で **Companion Server** と **Enable companion authorization** を有効にしてください。

### 2. スキンの配置
- 本フォルダを Rainmeter の Skins フォルダに配置します。
  - パス例： `C:\Users\<ユーザー名>\Documents\Rainmeter\Skins\YTMDesktopPlayer`

### 3. 初期設定・認証
1. **YTMDesktop** を起動します。
2. フォルダ内でスクリプトを実行します：
   ```bash
   python ytm_auth.py
   ```
3. YTMDesktop に表示されるポップアップで **「許可（Authorize）」** をクリックします。
4. フォルダ直下に `ytm_token.txt` が生成されます。

### 4. スキンの有効化
1. Rainmeter の管理ツールを開き、**「すべて再読み込み」** をクリックします。
2. `YTMDesktopPlayer\Main.ini` を選択し、**「ロード」** をクリックします。

---

## ⚠️ 制限事項・注意点 (Limitations & Notices)

- **バックグラウンドプロセス**:
  - スキン起動時に `fetch_ytm.py` がバックグラウンドで実行されます。スキン更新時に古いプロセスは自動で終了されます。
- **ポートの競合**:
  - ポート `9863` を使用するため、他アプリとの競合にご注意ください。
- **文字コード**:
  - `Main.ini` および `@Resources\Variables.inc` は **UTF-16 LE (BOM付き)** です。編集の際は文字コードを変更しないよう注意してください。
- **起動パス**:
  - カバーアートからの自動起動はデフォルトのインストールパス（`%LOCALAPPDATA%\youtube_music_desktop_app\youtube-music-desktop-app.exe`）を参照しています。
