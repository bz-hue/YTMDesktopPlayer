# /// script
# dependencies = [
#   "requests",
# ]
# ///

import os
import sys
import requests

def print_usage():
    print("使用方法: python ytm_control.py <command>")
    print("利用可能なコマンドの例: playPause, next, previous, volumeUp, volumeDown")

def main():
    if len(sys.argv) < 2:
        print("エラー: コマンドが指定されていません。")
        print_usage()
        sys.exit(1)

    command = sys.argv[1]
    base_dir = os.path.dirname(os.path.abspath(__file__))
    token_file_path = os.path.join(base_dir, "ytm_token.txt")

    # 1. Read token
    if not os.path.exists(token_file_path):
        print(f"エラー: トークンファイルが見つかりません: {token_file_path}")
        print("先に ytm_auth.py を実行して認証を完了させてください。")
        sys.exit(1)

    try:
        with open(token_file_path, "r", encoding="utf-8") as f:
            token = f.read().strip()
    except IOError as e:
        print(f"エラー: トークンファイルの読み込みに失敗しました: {e}")
        sys.exit(1)

    if not token:
        print("エラー: トークンファイルが空です。")
        sys.exit(1)

    # 2. Send command to YTMDesktop (127.0.0.1 for IPv6 compatibility)
    url = "http://127.0.0.1:9863/api/v1/command"
    headers = {
        "Authorization": token,  # YTMDesktop API v1 requires raw token without "Bearer "
        "Content-Type": "application/json"
    }
    payload = {
        "command": command
    }

    print(f"コマンド '{command}' を送信しています...")
    try:
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code == 401:
            print("エラー: 認証エラーが発生しました（401 Unauthorized）。トークンが無効または期限切れです。")
            sys.exit(1)
        response.raise_for_status()
        print("成功: コマンドが正常に送信されました。")
    except requests.exceptions.RequestException as e:
        print(f"エラー: YTMDesktop APIへの送信に失敗しました: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
