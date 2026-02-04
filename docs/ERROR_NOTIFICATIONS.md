# 409 Error Notification Feature

## Overview

The ticket monitor now automatically detects **409 Conflict** errors and sends you immediate notifications when authentication fails. This helps you know right away when cookies need to be refreshed, instead of discovering it later in the logs.

## What is a 409 Error?

A **409 Conflict** error from the TixPlus API means:
- Your authentication cookies have expired
- Your session is no longer valid
- The API is rejecting your requests

When this happens, the monitor cannot fetch ticket data until you update the cookies.

## How It Works

### 1. Automatic Detection
The API client monitors all HTTP responses and detects 409 status codes automatically.

### 2. Immediate Notification
When a 409 error is detected, you'll receive a notification via:
- **Telegram** (if configured)
- **Discord** (if configured)

The notification includes:
- Clear explanation of the problem
- Step-by-step instructions to fix it
- Link to detailed authentication guide

### 3. Smart Throttling
To avoid notification spam, the system will:
- Send at most **one notification per hour**
- Continue monitoring in the background
- Log all errors for your review

## Example Notification

You'll receive a message like this:

```
⚠️ **Authentication Error Detected**

The ticket monitor encountered a **409 Conflict** error. 
This usually means your authentication cookies have expired.

**Action Required:**
1. Open Chrome DevTools on https://tradead.tixplus.jp/wbc2026
2. Copy fresh cookies from Network tab
3. Update your `config.yaml` file
4. Restart the monitor

See `AUTHENTICATION.md` for detailed instructions.

⏰ You will receive this notification at most once per hour.
```

## What To Do When You Get This Notification

### Step 1: Get Fresh Cookies
Follow the guide in `AUTHENTICATION.md` or use the quick method:

1. Open Chrome and go to: https://tradead.tixplus.jp/wbc2026
2. Press **F12** to open DevTools
3. Go to **Network** tab
4. Refresh the page
5. Click on any request to `/listings/`
6. Right-click → **Copy** → **Copy as cURL (bash)**
7. Save to `api_refresh.txt`

### Step 2: Extract and Update
Run the extraction script:

```bash
cd /Users/hylu/Sync/tixplus-wbc
source venv/bin/activate
python extract_cookies.py
```

This will:
- Extract cookies from your curl command
- Extract `x-xsrf-token`
- Extract `x-inertia-version` (NEW!)
- Save everything to `extracted_config.yaml`

### Step 3: Update Config
Copy the headers from `extracted_config.yaml` to your `config.yaml`:

```yaml
headers:
  accept: "text/html, application/xhtml+xml"
  accept-language: "zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7"
  content-type: "application/json"
  user-agent: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
  referer: "https://tradead.tixplus.jp/wbc2026"
  x-xsrf-token: "YOUR_NEW_TOKEN"
  cookie: "YOUR_NEW_COOKIE"
  x-inertia: "true"
  x-inertia-version: "YOUR_NEW_VERSION"  # This is now extracted automatically!
  x-requested-with: "XMLHttpRequest"
```

### Step 4: Restart Monitor
Restart your ticket monitor:

```bash
# If running in terminal
Ctrl+C  # Stop the monitor
python -m src.main  # Start again

# If running as Lambda or background service
# Redeploy or restart the service
```

## Enhanced Cookie Extraction

The `extract_cookies.py` script has been enhanced to also extract the `x-inertia-version` header, which can change when the TixPlus website is updated.

### What's New
- ✅ Extracts `x-inertia-version` automatically
- ✅ Shows warning if version not found
- ✅ Includes version in output config
- ✅ Helps prevent version mismatch errors

### Example Output
```
✓ Found cookies in api_refresh.txt
✓ Found x-inertia-version: 28479c5d7f682a6a9612be31f83b379d

================================================================================
Add these to your config.yaml under 'headers:'
================================================================================
```

## Technical Details

### Code Changes

#### 1. API Client (`src/api_client.py`)
- Added `error_callback` parameter to constructor
- Detects 409 errors in `fetch_endpoint()` method
- Includes throttling logic to prevent spam
- Tracks last notification time

#### 2. Main Monitor (`src/main.py`)
- Added `_handle_api_error()` callback method
- Added `_send_409_notification()` async method
- Integrated with existing notifier system
- Works with both Telegram and Discord

#### 3. Cookie Extractor (`extract_cookies.py`)
- Enhanced to extract `x-inertia-version` header
- Updated output format to include version
- Better error messages and warnings

### Configuration

No configuration changes needed! The feature works automatically if you have:
- Telegram bot token + chat ID, OR
- Discord webhook URL

If no notifier is configured, errors are still logged but no notifications are sent.

## Troubleshooting

### Not Receiving Notifications?

1. **Check notifier configuration**
   ```bash
   # Verify in config.yaml
   telegram_bot_token: "your_token"
   telegram_chat_id: "your_chat_id"
   # OR
   discord_webhook_url: "your_webhook_url"
   ```

2. **Test your notifier**
   ```bash
   python test_telegram.py  # For Telegram
   python test_discord.py   # For Discord
   ```

3. **Check logs**
   ```bash
   tail -f logs/ticket_monitor.log
   # Look for: "Sent 409 error notification"
   ```

### Still Getting 409 Errors After Update?

1. **Verify cookies are fresh**
   - Make sure you copied from a RECENT browser request
   - Cookies should be 500+ characters long

2. **Check all headers**
   - Ensure `x-xsrf-token` matches the `XSRF-TOKEN` in cookie
   - Verify `x-inertia-version` is current

3. **Try a different browser session**
   - Sometimes you need to log in again on the website
   - Clear browser cache and get fresh cookies

## Benefits

✅ **Immediate awareness** - Know right away when auth fails  
✅ **Reduced downtime** - Fix issues faster  
✅ **Better monitoring** - Don't miss tickets due to expired auth  
✅ **Automated extraction** - `x-inertia-version` now included  
✅ **Smart throttling** - No notification spam  

## Related Documentation

- [AUTHENTICATION.md](AUTHENTICATION.md) - Detailed cookie extraction guide
- [QUICKSTART.md](QUICKSTART.md) - General setup instructions
- [TELEGRAM_SETUP.md](TELEGRAM_SETUP.md) - Telegram bot setup
- [get_cookies_guide.md](get_cookies_guide.md) - Step-by-step cookie guide

## Questions?

If you have questions or issues with the notification system:
1. Check the logs: `logs/ticket_monitor.log`
2. Review the authentication guide: `AUTHENTICATION.md`
3. Test your notifier configuration
4. Ensure cookies are fresh and complete
