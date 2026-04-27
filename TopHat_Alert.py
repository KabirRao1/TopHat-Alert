import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request

# ─────────────────────────────────────────────
#  CONFIGURATION — fill these in
# ─────────────────────────────────────────────

# From the console: localStorage.getItem('jwt/accessToken')
ACCESS_TOKEN = ""  # No need to fill this because refresh token handles that.

# From the console: localStorage.getItem('jwt/refreshToken')
REFRESH_TOKEN = "7e745af7f35d48e49f6e4a78754af8b9"

COURSE_ID = "1089359"
POLL_INTERVAL = 5  # seconds between checks

# ─────────────────────────────────────────────
#  CONSTANTS — don't touch
# ─────────────────────────────────────────────

BASE_URL = "https://app.tophat.com/api"
ATTENDANCE_URL = f"{BASE_URL}/v3/attendance/get_active_attendance/?course_id={COURSE_ID}"
REFRESH_URL = "https://app.tophat.com/identity/v1/refresh_jwt/"


# ─────────────────────────────────────────────
#  TOKEN MANAGEMENT
# ─────────────────────────────────────────────

def get_headers():
    return {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }


def refresh_access_token():
    global ACCESS_TOKEN, REFRESH_TOKEN
    body = json.dumps({"th_jwt_refresh": REFRESH_TOKEN}).encode()
    req = urllib.request.Request(
        REFRESH_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "platform": "WEB",
            "tophat-appname": "fe-gradebook",
            "tophat-appversion": "32424f9e1eeb3286c2f07c42036082272742f68d",
            "origin": "https://app.tophat.com",
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())
            new_token = (data.get("access") or data.get("token") or
                         data.get("jwt") or data.get("access_token") or
                         data.get("accessToken") or data.get("th_jwt"))
            if new_token:
                ACCESS_TOKEN = new_token
                new_refresh = data.get("th_jwt_refresh") or data.get("refresh") or data.get("refresh_token")
                if new_refresh:
                    REFRESH_TOKEN = new_refresh
                    print("✅ Refresh token also rotated")
                print("✅ Token refreshed successfully")
                return True
    except Exception as e:
        print(f"❌ Refresh failed: {e}")
    return False


# ─────────────────────────────────────────────
#  ALERT
# ─────────────────────────────────────────────

def alert(attendance_data: list):
    print("\n" + "=" * 50)
    print("⚠️  ATTENDANCE / QUESTION DETECTED ON TOPHAT!")
    print("=" * 50)
    for item in attendance_data:
        for key, val in item.items():
            print(f"  {key}: {val}")
    print("=" * 50 + "\n")

    if sys.platform == "win32":
        import winsound
        import ctypes
        # Beep in background so it doesn't block the popup
        threading.Thread(target=lambda: [winsound.Beep(1000, 400) for _ in range(5)], daemon=True).start()
        ctypes.windll.user32.MessageBoxW(
            0,
            "Attendance / question is now live — go go go!",
            "🎓 TopHat Time!!!!",
            0x00001000  # stays on top
        )

    elif sys.platform == "darwin":
        os.system(
            """osascript -e 'display notification "Attendance is now live!" with title "🎓 TopHat Time!!!!" sound name "Glass"'""")
        os.system("say 'TopHat Time!'")

    else:
        os.system('notify-send "🎓 TopHat Time!!!!" "Attendance is now live!"')
        os.system("echo '\a'")


def beep_connected():
    if sys.platform == "win32":
        import winsound
        winsound.Beep(800, 200)
        time.sleep(0.1)
        winsound.Beep(1000, 200)
        time.sleep(0.1)
        winsound.Beep(1200, 300)
    elif sys.platform == "darwin":
        os.system("say 'connected'")
    else:
        print("\a")


# ─────────────────────────────────────────────
#  FETCH ACTIVE ATTENDANCE
# ─────────────────────────────────────────────

def fetch_active_attendance():
    req = urllib.request.Request(ATTENDANCE_URL, headers=get_headers())
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print("⚠️  Token expired, attempting refresh...")
            if refresh_access_token():
                return fetch_active_attendance()  # retry immediately
            return None
        elif e.code == 403:
            print("❌ Permission denied. Are you enrolled in this course?")
            sys.exit(1)
        else:
            print(f"⚠️  HTTP {e.code}, retrying...")
            return None
    except urllib.error.URLError:
        print("⚠️  Connection error, retrying...")
        return None
    except Exception as e:
        print(f"⚠️  Unexpected error: {e}")
        return None


# ─────────────────────────────────────────────
#  MAIN LOOP
# ─────────────────────────────────────────────

def monitor():
    global ACCESS_TOKEN

    print("🔍 TopHat Monitor Started")
    print(f"   Course ID     : {COURSE_ID}")
    print(f"   Polling every : {POLL_INTERVAL} seconds")
    print(f"   Press Q + Enter to stop.\n")

    if not ACCESS_TOKEN:
        print("⏳ No access token found, fetching via refresh token...")
        if not refresh_access_token():
            print("❌ Could not get access token. Check your REFRESH_TOKEN.")
            sys.exit(1)

        print(f"✅ Access token obtained.\n")

    print("⏳ Connecting to TopHat...")
    baseline = None
    while baseline is None:
        baseline = fetch_active_attendance()
        if baseline is None:
            time.sleep(POLL_INTERVAL)

    print(f"✅ Connected. Monitoring for questions...\n")
    beep_connected()

    was_active = len(baseline) > 0

    stop_event = threading.Event()

    def wait_for_quit():
        while True:
            user_input = input()
            if user_input.strip().lower() == "q":
                print("\n👋 Monitor stopped.")
                stop_event.set()
                os._exit(0)

    quit_thread = threading.Thread(target=wait_for_quit, daemon=True)
    quit_thread.start()

    while not stop_event.is_set():
        time.sleep(POLL_INTERVAL)

        current = fetch_active_attendance()
        if current is None:
            continue

        is_active = len(current) > 0

        if is_active and not was_active:
            alert(current)
        elif not is_active and was_active:
            print("ℹ️  Attendance closed.")

        was_active = is_active


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    # Uncomment to test notification, then re-comment:
    # alert([{"status": "This is a test notification!"}])

    monitor()
