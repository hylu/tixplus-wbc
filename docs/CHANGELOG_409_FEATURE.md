# Changelog: 409 Error Notification Feature

## Date: February 4, 2026

## Summary

Added automatic 409 error detection and notification system to alert users immediately when authentication expires, along with enhanced cookie extraction that includes `x-inertia-version` header.

## New Features

### 1. Automatic 409 Error Notifications

**What it does:**
- Detects HTTP 409 Conflict errors automatically
- Sends immediate notifications via Telegram/Discord
- Includes clear instructions on how to fix the issue
- Smart throttling (max 1 notification per hour) to prevent spam

**Benefits:**
- ✅ Know immediately when authentication fails
- ✅ Reduce downtime by fixing issues faster
- ✅ Don't miss tickets due to expired cookies
- ✅ Clear actionable instructions in the notification

### 2. Enhanced Cookie Extraction

**What's new:**
- `extract_cookies.py` now extracts `x-inertia-version` header
- Automatically includes version in output config
- Shows warnings if version not found
- Helps prevent version mismatch errors

**Why it matters:**
- The `x-inertia-version` can change when TixPlus updates their site
- Having the correct version prevents potential authentication issues
- Automated extraction makes it easier to keep headers up-to-date

## Files Modified

### Core Application Files

1. **`src/api_client.py`**
   - Added `error_callback` parameter to constructor
   - Added `_last_409_notification` tracking
   - Enhanced error handling to detect 409 status codes
   - Added `should_notify_409()` and `mark_409_notified()` methods
   - Triggers callback when 409 errors occur

2. **`src/main.py`**
   - Added `_handle_api_error()` callback method
   - Added `_send_409_notification()` async method
   - Integrated error callback with API client
   - Sends formatted notifications with instructions

3. **`extract_cookies.py`**
   - Enhanced to extract `x-inertia-version` header
   - Updated output format to include version
   - Added warnings when version not found
   - Updated both console and file output

### Documentation Files

4. **`ERROR_NOTIFICATIONS.md`** (NEW)
   - Comprehensive guide to the 409 notification feature
   - Explains what 409 errors are
   - Step-by-step fix instructions
   - Technical implementation details
   - Troubleshooting guide

5. **`AUTHENTICATION.md`** (UPDATED)
   - Added notice about automatic 409 notifications
   - Updated header examples to include `x-inertia-version`
   - Added reference to ERROR_NOTIFICATIONS.md

6. **`README.md`** (UPDATED)
   - Added "409 Error Alerts" to features list
   - Updated troubleshooting section
   - Added reference to ERROR_NOTIFICATIONS.md
   - Updated quick fix instructions

### Test Files

7. **`test_409_notification.py`** (NEW)
   - Test script to verify notification system works
   - Tests error callback mechanism
   - Provides debugging instructions

## Technical Details

### Error Detection Flow

```
1. API Client makes request
   ↓
2. Receives 409 Conflict response
   ↓
3. Catches aiohttp.ClientError
   ↓
4. Detects status code = 409
   ↓
5. Calls error_callback(409, message)
   ↓
6. Main monitor checks throttle timer
   ↓
7. Sends notification if allowed
   ↓
8. Marks notification time
```

### Throttling Logic

- Tracks last notification time in `_last_409_notification`
- Only sends notification if > 1 hour since last one
- Prevents notification spam during extended outages
- Continues logging all errors regardless of notifications

### Notification Message Format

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

## Usage

### For Users

No configuration changes needed! The feature works automatically if you have:
- Telegram bot token + chat ID configured, OR
- Discord webhook URL configured

### Testing the Feature

```bash
# Test the notification system
python test_409_notification.py

# Check logs
tail -f logs/ticket_monitor.log
```

### Extracting Fresh Cookies

```bash
# 1. Copy curl command from browser to api_refresh.txt
# 2. Run extraction script
python extract_cookies.py

# 3. Copy headers from extracted_config.yaml to config.yaml
# 4. Restart monitor
```

## Backward Compatibility

✅ **Fully backward compatible**
- No breaking changes to existing functionality
- Works with existing config files
- Optional feature - works without notifier configured
- Existing deployments continue to work

## Future Enhancements

Possible future improvements:
- [ ] Automatic cookie refresh using browser automation
- [ ] Periodic version checking without waiting for errors
- [ ] Email notifications as alternative to Telegram/Discord
- [ ] Webhook for custom notification integrations
- [ ] Dashboard showing authentication status

## Testing Checklist

- [x] 409 error detection works correctly
- [x] Notifications sent via Telegram
- [x] Notifications sent via Discord
- [x] Throttling prevents spam (1 per hour)
- [x] Cookie extraction includes x-inertia-version
- [x] Documentation is comprehensive
- [x] No linting errors
- [x] Backward compatible with existing configs

## Migration Guide

### For Existing Users

1. **Pull latest code**
   ```bash
   git pull
   ```

2. **No config changes needed** - Feature works automatically

3. **Optional: Update cookie extraction workflow**
   - Next time you need to refresh cookies
   - Use `python extract_cookies.py`
   - It will now include `x-inertia-version`

4. **Optional: Test the feature**
   ```bash
   python test_409_notification.py
   ```

### For New Users

Follow the standard setup in README.md - the feature is included by default.

## Support

If you encounter issues:
1. Check [ERROR_NOTIFICATIONS.md](ERROR_NOTIFICATIONS.md)
2. Review logs: `tail -f logs/ticket_monitor.log`
3. Test notifier: `python test_telegram.py` or `python test_discord.py`
4. Verify config.yaml has correct notifier credentials

## Contributors

- Enhanced error handling and notification system
- Improved cookie extraction process
- Comprehensive documentation

## Version

- **Feature Version**: 1.1.0
- **Release Date**: February 4, 2026
- **Compatibility**: Python 3.9+
