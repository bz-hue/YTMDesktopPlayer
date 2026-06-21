# /// script
# dependencies = [
#   "requests",
# ]
# ///

import os
import sys
import time
import requests
import subprocess
import re

def kill_other_instances():
    """自分自身以外の fetch_ytm.py プロセスを強制終了し、多重起動やゾンビプロセスを防ぐ"""
    current_pid = os.getpid()
    parent_pid = os.getppid() if hasattr(os, "getppid") else None
    try:
        # wmic で実行中の python.exe プロセス一覧を取得
        out = subprocess.check_output('wmic process where "name=\'python.exe\'" get processid,commandline', shell=True)
        text = out.decode('utf-8', errors='ignore')
        
        lines = text.strip().splitlines()
        if len(lines) <= 1:
            return
            
        header = lines[0]
        pid_idx = header.find("ProcessId")
        cmd_idx = header.find("CommandLine")
        
        if pid_idx == -1 or cmd_idx == -1:
            return
            
        for line in lines[1:]:
            if not line.strip():
                continue
            
            cmd = line[cmd_idx:pid_idx].strip()
            pid_str = line[pid_idx:].strip()
            
            if not pid_str:
                continue
                
            try:
                pid = int(pid_str.split()[0])
            except ValueError:
                match = re.search(r'\d+', pid_str)
                if match:
                    pid = int(match.group(0))
                else:
                    continue
                    
            if pid == current_pid or (parent_pid and pid == parent_pid):
                continue
                
            # 自分以外の fetch_ytm.py プロセスをキル
            if "fetch_ytm.py" in cmd:
                try:
                    subprocess.run(f"taskkill /F /PID {pid}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                except Exception:
                    pass
    except Exception:
        pass

def get_state(token):
    url_state = "http://127.0.0.1:9863/api/v1/state"
    headers = {
        "Authorization": token  # YTMDesktop API v1 requires raw token without "Bearer "
    }
    response = requests.get(url_state, headers=headers, timeout=5)
    if response.status_code == 401:
        print("エラー: 認証エラーが発生しました（401 Unauthorized）。トークンが無効または期限切れです。")
        print("ytm_auth.py を実行して再認証してください。")
        sys.exit(1)
    response.raise_for_status()
    return response.json()

def main():
    # 引数に --loop が含まれている場合は常駐監視モードで実行
    loop_mode = "--loop" in sys.argv
    
    # 多重起動防止・ゾンビプロセスのクリーンアップを実行
    if loop_mode:
        kill_other_instances()

    base_dir = os.path.dirname(os.path.abspath(__file__))
    resources_dir = os.path.join(base_dir, "@Resources")
    os.makedirs(resources_dir, exist_ok=True)

    # 既存の Variables.inc を読み込み、初回起動時の重複書き込み・リフレッシュを防止する
    last_track = None
    last_artist = None
    last_like = None
    variables_path = os.path.join(resources_dir, "Variables.inc")
    if os.path.exists(variables_path):
        try:
            with open(variables_path, "r", encoding="utf-16") as f:
                content = f.read()
                # 変数を抽出
                track_match = re.search(r"TrackName=(.*)", content)
                artist_match = re.search(r"ArtistName=(.*)", content)
                like_match = re.search(r"LikeStatus=(.*)", content)
                if track_match:
                    last_track = track_match.group(1).strip()
                if artist_match:
                    last_artist = artist_match.group(1).strip()
                if like_match:
                    last_like = like_match.group(1).strip()
        except Exception:
            pass

    token_file_path = os.path.join(base_dir, "ytm_token.txt")

    # 1. Read token
    if not os.path.exists(token_file_path):
        print(f"エラー: トークンファイルが見つかりません: {token_file_path}")
        print("最初に ytm_auth.py を実行して認証を行ってください。")
        sys.exit(1)

    try:
        with open(token_file_path, "r", encoding="utf-8") as f:
            token = f.read().strip()
    except IOError as e:
        print(f"エラー: トークンファイルの読み込みに失敗しました: {e}")
        sys.exit(1)

    if not token:
        print("エラー: トークンファイルが空です。ytm_auth.py を再実行してください。")
        sys.exit(1)



    print("=" * 60)
    print(" YTMDesktop Monitor Service " + ("(Loop Mode)" if loop_mode else "(Single Run)"))
    print("=" * 60)

    while True:
        try:
            state = get_state(token)
            video_data = state.get("video")
            
            if not video_data:
                track_name = "再生情報がありません"
                artist_name = "YTMDesktopで曲を再生してください"
                like_status = "INDIFFERENT"
                thumbnails = []
            else:
                track_name = video_data.get("title", "Unknown Track")
                artist_name = video_data.get("author", "Unknown Artist")
                raw_like = video_data.get("likeStatus", "INDIFFERENT")
                
                # YTMDesktop API returns integers (2=LIKE, 1=INDIFFERENT, 0=DISLIKE)
                if str(raw_like) == "2":
                    like_status = "LIKE"
                elif str(raw_like) == "1":
                    like_status = "INDIFFERENT"
                elif str(raw_like) == "0":
                    like_status = "DISLIKE"
                elif not raw_like:
                    like_status = "INDIFFERENT"
                else:
                    like_status = str(raw_like)
                
                thumbnails = video_data.get("thumbnails", [])

            # 変更検知：曲名、アーティスト名、または評価ステートが変わった場合のみ処理を実行
            if track_name != last_track or artist_name != last_artist or like_status != last_like:
                print(f"\n変更を検知: {track_name} - {artist_name} (Like: {like_status})")
                
                # 2. Download Album Art
                cover_path = os.path.join(resources_dir, "cover.jpg")
                if thumbnails:
                    thumbnail_url = thumbnails[-1].get("url")
                    if thumbnail_url:
                        try:
                            img_response = requests.get(thumbnail_url, timeout=10)
                            img_response.raise_for_status()
                            with open(cover_path, "wb") as f:
                                f.write(img_response.content)
                            print(f"アルバムアートを更新しました: {cover_path}")
                        except Exception as e:
                            print(f"警告: アルバムアートのダウンロードに失敗しました: {e}")
                
                # 3. Write Variables.inc (UTF-16 LE with BOMで保存して文字化けを防止)
                variables_path = os.path.join(resources_dir, "Variables.inc")
                try:
                    # Rainmeterの親スキン(Main.ini)がUTF-16 LEであるため、
                    # 子スキン(Variables.inc)もUTF-16 LE with BOMで統一して文字化けを完全に防止する。
                    # 'utf-16' を指定すると、自動でプラットフォーム依存 of BOM（WindowsではUTF-16 LE BOM）が書き込まれます。
                    with open(variables_path, "w", encoding="utf-16") as f:
                        # 改行コードもWindows標準 of BOM（WindowsではUTF-16 LE BOM）が書き込まれます。
                        f.write("; Variables\r\n")
                        f.write("[Variables]\r\n")
                        f.write(f"TrackName={track_name}\r\n")
                        f.write(f"ArtistName={artist_name}\r\n")
                        f.write(f"LikeStatus={like_status}\r\n")
                        f.write("CoverName=cover.jpg\r\n")
                    print(f"Variables.inc を更新しました: {variables_path}")
                except IOError as e:
                    print(f"エラー: Variables.inc の書き込みに失敗しました: {e}")
                    if not loop_mode:
                        sys.exit(1)
                
                # 4. Refresh Rainmeter skin automatically
                # Detect skin folder name from path (e.g., "YTMDesktopPlayer") relative to "Skins"
                skin_path = ""
                parts = base_dir.replace("\\", "/").split("/Skins/")
                if len(parts) > 1:
                    skin_path = parts[1]
                else:
                    skin_path = "YTMDesktopPlayer"

                rainmeter_path = r"C:\Program Files\Rainmeter\Rainmeter.exe"
                if os.path.exists(rainmeter_path):
                    try:
                        subprocess.run([rainmeter_path, "!Refresh", skin_path], check=False)
                        print(f"Rainmeterスキン ({skin_path}) をリフレッシュしました。")
                    except Exception as e:
                        print(f"警告: Rainmeter のリフレッシュに失敗しました: {e}")

                last_track = track_name
                last_artist = artist_name
                last_like = like_status

        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
            # YTMDesktop is actually closed or not responding
            print(f"\rYTMDesktopへの接続エラー... ({e})", end="", flush=True)

            # 未起動時の状態をVariables.incに書き込み、変更があればリフレッシュする
            track_name = "YTMDesktop 未起動"
            artist_name = "画像をクリックして起動"
            like_status = "INDIFFERENT"

            if track_name != last_track or artist_name != last_artist or like_status != last_like:
                variables_path = os.path.join(resources_dir, "Variables.inc")
                try:
                    with open(variables_path, "w", encoding="utf-16") as f:
                        f.write("; Variables\r\n")
                        f.write("[Variables]\r\n")
                        f.write(f"TrackName={track_name}\r\n")
                        f.write(f"ArtistName={artist_name}\r\n")
                        f.write(f"LikeStatus={like_status}\r\n")
                        f.write("CoverName=default_cover.png\r\n")
                    print(f"\nVariables.inc を未起動ステートに更新しました: {variables_path}")
                except IOError as e_io:
                    print(f"エラー: Variables.inc の書き込みに失敗しました: {e_io}")

                skin_path = ""
                parts = base_dir.replace("\\", "/").split("/Skins/")
                if len(parts) > 1:
                    skin_path = parts[1]
                else:
                    skin_path = "YTMDesktopPlayer"

                rainmeter_path = r"C:\Program Files\Rainmeter\Rainmeter.exe"
                if os.path.exists(rainmeter_path):
                    try:
                        subprocess.run([rainmeter_path, "!Refresh", skin_path], check=False)
                        print(f"Rainmeterスキン ({skin_path}) をリフレッシュしました。")
                    except Exception as e_rf:
                        print(f"警告: Rainmeter のリフレッシュに失敗しました: {e_rf}")

                last_track = track_name
                last_artist = artist_name
                last_like = like_status

            # エラー時は5秒待機して再接続を待つ
            if not loop_mode:
                sys.exit(1)
            time.sleep(5)
            continue
        except requests.exceptions.HTTPError as e:
            # Got a response, but it was an HTTP error (like 429)
            status_code = e.response.status_code if e.response is not None else "Unknown"
            print(f"\rYTMDesktop API エラー ({status_code}): リトライします...", end="", flush=True)
            if not loop_mode:
                sys.exit(1)
            if status_code == 429:
                time.sleep(5) # rate limit backoff
            else:
                time.sleep(2)
            continue
        except requests.exceptions.RequestException as e:
            # Other generic request errors
            print(f"\rAPIリクエストエラー: {e}", end="", flush=True)
            if not loop_mode:
                sys.exit(1)
            time.sleep(2)
            continue
        except Exception as e:
            print(f"\nエラーが発生しました: {e}")
            if not loop_mode:
                sys.exit(1)
        
        if not loop_mode:
            break
        
        # 1秒間隔で監視
        time.sleep(1)

if __name__ == "__main__":
    main()
