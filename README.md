# 🎓 TopHat Monitor

A lightweight Python script that polls the TopHat API every 5 seconds and instantly alerts you with a sound and popup when attendance or a question goes live in your course.

---

## Features

- 🔔 Instant Windows popup + beep alert when attendance opens
- 🔄 Auto-fetches and refreshes your access token — no manual token pasting needed
- 🛑 Clean exit by typing `q` + Enter
- 💡 Zero dependencies — uses only Python standard library

---

## Setup

### 1. Get your Refresh Token

1. Open [TopHat](https://app.tophat.com) in your browser and log in
2. Open DevTools (`F12`) → **Console** tab
3. Run:
   ```javascript
   localStorage.getItem('jwt/refreshToken')
   ```
4. Copy the value and paste it into `REFRESH_TOKEN` in the script

### 2. Get your Course ID

1. Open TopHat and navigate to your course   
2. Open DevTools (`F12`) → **Network** tab
3. Refresh the page
4. Look for any request with `course_id=XXXXXXX` in the URL — that number is your Course ID (use the filter bar)

   ![Network tab showing course_id](https://i.imgur.com/cxoCwKI.png)

5. Paste it into `COURSE_ID` in the script

### 3. Configure the script

Open `Tophat_Alert.py` and fill in the two values at the top:

```python
REFRESH_TOKEN = "your_refresh_token_here"
COURSE_ID     = "your_course_id_here"
```

Leave `ACCESS_TOKEN = ""` — it will be fetched automatically on startup.

---

## Running the Monitor

```bash
python monitor.py
```

You should see:

```
🔍 TopHat Monitor Started
   Course ID     : 1089359
   Polling every : 5 seconds
   Press Q + Enter to stop.

⏳ No access token found, fetching via refresh token...
✅ Token refreshed successfully
✅ Access token obtained.

⏳ Connecting to TopHat...
✅ Connected. Monitoring for questions...
```

When attendance opens, you'll hear beeps and see a popup:

```
==================================================
⚠️  ATTENDANCE / QUESTION DETECTED ON TOPHAT!
==================================================
```

---

## Stopping the Monitor

Type `q` and press **Enter** in the terminal.

---

## Testing

To test the alert popup and beeps without waiting for a real question, uncomment this line at the bottom of `monitor.py`:

```python
alert([{"status": "This is a test notification!"}])
```

Re-comment it before running the monitor normally.

---

## Token Expiry

| Token | Lifespan |
|---|---|
| Access Token | ~30 minutes (auto-refreshed) |
| Refresh Token | ~7 days |

After ~7 days, grab a new refresh token from the browser console using the same steps above.

---

## Requirements

- Python 3.6+
- Windows, macOS, or Linux
- No third-party packages needed
