# Quick Summary: 409 Error Notification Feature

## ✅ What's Been Implemented

### 1. Automatic 409 Error Notifications
Your ticket monitor now **automatically detects** when authentication expires (409 errors) and sends you an **immediate notification** via Telegram or Discord with instructions on how to fix it.

### 2. Enhanced Cookie Extraction
The `extract_cookies.py` script now automatically extracts the `x-inertia-version` header along with cookies and tokens, making it easier to keep all headers up-to-date.

## 🚀 How It Works

1. **Monitor detects 409 error** → Triggers notification system
2. **You receive alert** → Via Telegram/Discord with fix instructions
3. **You update cookies** → Using the enhanced extraction script
4. **Monitor continues** → Back to normal operation

## 📱 What You'll See

When a 409 error occurs, you'll receive:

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

## 🔧 How to Use

### When You Get a 409 Notification:

```bash
# 1. Copy curl command from browser DevTools
#    (Right-click request → Copy → Copy as cURL)
#    Save to api_refresh.txt

# 2. Extract headers (now includes x-inertia-version!)
python extract_cookies.py

# 3. Copy headers from extracted_config.yaml to config.yaml

# 4. Restart monitor
python -m src.main
```

### Test the Feature:

```bash
# Test that notifications work
python test_409_notification.py

# Check logs
tail -f logs/ticket_monitor.log
```

## 📚 Documentation

- **[ERROR_NOTIFICATIONS.md](ERROR_NOTIFICATIONS.md)** - Complete guide to the feature
- **[AUTHENTICATION.md](AUTHENTICATION.md)** - How to get fresh cookies
- **[CHANGELOG_409_FEATURE.md](CHANGELOG_409_FEATURE.md)** - Technical details

## ✨ Key Benefits

✅ **Immediate awareness** - Know right away when auth fails  
✅ **Faster fixes** - Clear instructions in the notification  
✅ **Better uptime** - Less time with broken authentication  
✅ **Auto-extraction** - `x-inertia-version` now included  
✅ **No spam** - Smart throttling (max 1/hour)  
✅ **Zero config** - Works automatically with existing setup  

## 🎯 No Action Required

The feature is **already active** and works with your existing configuration. No changes needed unless you want to test it!

## 📝 Files Changed

**Core:**
- `src/api_client.py` - Error detection
- `src/main.py` - Notification sending
- `extract_cookies.py` - Enhanced extraction

**Documentation:**
- `ERROR_NOTIFICATIONS.md` (NEW)
- `AUTHENTICATION.md` (UPDATED)
- `README.md` (UPDATED)
- `test_409_notification.py` (NEW)

## ❓ Questions?

Check the comprehensive guides:
1. [ERROR_NOTIFICATIONS.md](ERROR_NOTIFICATIONS.md) - Feature details
2. [AUTHENTICATION.md](AUTHENTICATION.md) - Cookie management
3. [CHANGELOG_409_FEATURE.md](CHANGELOG_409_FEATURE.md) - Technical details
