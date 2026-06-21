# /// script
# dependencies = [
#   "requests",
# ]
# ///

import os
import sys
import requests

def main():
    print("=" * 60)
    print(" YTMDesktop v2 API Authentication Script")
    print("=" * 60)

    # Step 1: Request authorization code
    url_code = "http://127.0.0.1:9863/api/v1/auth/requestcode"
    payload_code = {
        "appId": "rainmeter",
        "appName": "Rainmeter Sync",
        "appVersion": "1.0.0"
    }

    print("YTMDesktopから認証コードを要求しています...")
    try:
        response = requests.post(url_code, json=payload_code)
        if response.status_code == 403:
            try:
                err_data = response.json()
                if err_data.get("code") == "AUTHORIZATION_DISABLED":
                    print("\nエラー: YTMDesktop側で新しい認証要求が制限されています。")
                    print("【解決方法】")
                    print("1. YTMDesktopの設定（歯車アイコン）>「Integrations（統合）」を開きます。")
                    print("2.「Companion Server」がオンになっていることを確認します。")
                    print("3.「Enable companion authorization（コンパニオンの承認を有効にする）」をオンに設定してください。")
                    print("4. その後、このスクリプトをもう一度実行してください。\n")
                    sys.exit(1)
            except ValueError:
                pass
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        print(f"エラー: YTMDesktop APIへの接続に失敗しました: {e}")
        print("YTMDesktopが起動しており、APIが有効になっているか確認してください。")
        sys.exit(1)
    except ValueError:
        print("エラー: レスポンスの解析に失敗しました。")
        sys.exit(1)

    code = data.get("code")
    if not code:
        print("エラー: レスポンスに認証コードが含まれていません。")
        sys.exit(1)

    # Step 2: Show code and instruct user
    print("\n" + "*" * 60)
    print("                 【 認証コード 】")
    print(f"                  {code}")
    print("*" * 60 + "\n")
    print(">>> YTMDesktopの画面にポップアップ（承認要求）が表示されます。")
    print(">>> 『許可（Authorize）』ボタンをクリックしてください。")
    print(">>> 許可されるまでこのスクリプトは待機します（最大30秒）。")
    print("-" * 60)

    # Step 3: Request token (blocks up to 30 seconds)
    url_token = "http://127.0.0.1:9863/api/v1/auth/request"
    payload_token = {
        "appId": "rainmeter",
        "code": code
    }

    try:
        print("承認待ちです...")
        token_response = requests.post(url_token, json=payload_token, timeout=35)
        token_response.raise_for_status()
        token_data = token_response.json()
    except requests.exceptions.Timeout:
        print("\nエラー: 承認待ちがタイムアウトしました。もう一度スクリプトを実行してください。")
        sys.exit(1)
    except requests.exceptions.RequestException as e:
        print(f"\nエラー: トークンの要求中にエラーが発生しました: {e}")
        sys.exit(1)
    except ValueError:
        print("\nエラー: トークンレスポンスの解析に失敗しました。")
        sys.exit(1)

    token = token_data.get("token")
    if not token:
        print("\nエラー: トークンが取得できませんでした。")
        sys.exit(1)

    # Step 4: Save token
    token_file_path = os.path.join(os.path.dirname(__file__), "ytm_token.txt")
    try:
        with open(token_file_path, "w", encoding="utf-8") as f:
            f.write(token)
        print("\n" + "=" * 60)
        print("認証が成功しました！")
        print(f"トークンを {token_file_path} に保存しました。")
        print("=" * 60)
    except IOError as e:
        print(f"\nエラー: トークンファイルの保存に失敗しました: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
