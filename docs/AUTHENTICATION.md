# Authentication Guide for TixPlus API

The TixPlus API requires authentication cookies to access ticket listings. These cookies expire periodically and need to be refreshed.

## 🆕 Automatic 409 Error Notifications

**NEW:** The monitor now automatically detects 409 errors and sends you notifications! You'll receive an alert via Telegram/Discord when authentication fails, with instructions on how to fix it.

See [ERROR_NOTIFICATIONS.md](ERROR_NOTIFICATIONS.md) for details.

## Why 409 Conflict Error?

The **HTTP 409 Conflict** error means the API rejected your request because:
- Missing authentication cookies
- Expired session tokens
- Invalid XSRF token
- Outdated x-inertia-version header

## How to Get Fresh Cookies

### Method 1: Chrome DevTools (Recommended)

1. **Open the website in Chrome**
   - Go to: https://tradead.tixplus.jp/wbc2026

2. **Open DevTools**
   - Press `F12` or `Cmd+Option+I` (Mac) / `Ctrl+Shift+I` (Windows)

3. **Go to Network Tab**
   - Click the "Network" tab in DevTools
   - Check "Preserve log" if available

4. **Refresh the page**
   - Press `F5` or click refresh
   - You'll see network requests appear

5. **Find a listings request**
   - Look for a request to `/buy/bidding/listings/`
   - Click on it

6. **Copy headers**
   - Scroll down to "Request Headers"
   - Find and copy:
     - `cookie:` (entire value)
     - `x-xsrf-token:` (entire value)

7. **Update config.yaml**
   ```yaml
   headers:
     accept: "text/html, application/xhtml+xml"
     accept-language: "zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7"
     content-type: "application/json"
     user-agent: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
     referer: "https://tradead.tixplus.jp/wbc2026"
     cookie: "PASTE_ENTIRE_COOKIE_VALUE_HERE"
     x-xsrf-token: "PASTE_XSRF_TOKEN_HERE"
     x-inertia: "true"
     x-inertia-version: "PASTE_VERSION_HERE"  # This can change when site updates
     x-requested-with: "XMLHttpRequest"
   ```

### Method 2: Copy from curl command

If you have a working curl command (like in api1.txt):

1. **Find the cookie line** (starts with `-b`)
   ```bash
   -b '__utma=...; XSRF-TOKEN=...; _session=...'
   ```

2. **Find the x-xsrf-token line**
   ```bash
   -H 'x-xsrf-token: eyJpdiI6...'
   ```

3. **Update config.yaml** with these values

## Cookie Expiration

**Important:** These cookies typically expire after:
- Session timeout (varies, usually 1-24 hours)
- Logout from the website
- Browser restart (sometimes)

When cookies expire, you'll see 409 errors again and need to refresh them.

## Alternative: Use Environment Variables

For security and easier updates, you can set cookies via environment variables:

```bash
export TIXPLUS_COOKIE="your_cookie_here"
export TIXPLUS_XSRF_TOKEN="your_token_here"
```

Then modify `src/config.py` to read from these variables (would require code changes).

## Automation Considerations

### Option 1: Manual Refresh (Current)
- Update cookies manually when they expire
- Simple but requires intervention
- Good for short-term monitoring

### Option 2: Browser Automation (Advanced)
- Use Selenium/Playwright to maintain session
- Automatically refresh cookies
- More complex but fully automated
- Requires browser installation

### Option 3: API Authentication (If Available)
- Check if TixPlus offers API keys or OAuth
- Most reliable for long-term automation
- May require contacting TixPlus

## Testing After Update

After updating cookies:

```bash
# Test a single check
python -c "import asyncio; from src.main import TicketMonitor; asyncio.run(TicketMonitor().run_once())"

# Check logs for success
tail -f logs/ticket_monitor.log
```

You should see:
```
INFO - Fetching data from 6 endpoints...
INFO - Successfully fetched 6/6 endpoints
```

Instead of:
```
ERROR - HTTP error fetching ...: 409, message='Conflict'
```

## Troubleshooting

### Still getting 409 errors?
1. Make sure you copied the **entire** cookie string (it's very long)
2. Check that x-xsrf-token matches the XSRF-TOKEN cookie value
3. Try accessing the website in your browser first to ensure you have a valid session
4. Clear your browser cache and get fresh cookies

### Getting 403 Forbidden?
- The website may have rate limiting
- Try reducing polling_interval in config.yaml
- Use a different user-agent

### Getting 401 Unauthorized?
- You may need to log in to the website first
- Check if the website requires account authentication

## Security Notes

⚠️ **Important:**
- Never commit cookies to git (they're in .gitignore)
- Cookies contain session tokens - treat them like passwords
- Don't share your cookies publicly
- Use environment variables for sensitive data in production

## Need Help?

If you continue having issues:
1. Check if you can access the listings in your browser
2. Verify the API endpoints haven't changed
3. Check if TixPlus has updated their authentication mechanism
4. Consider reaching out to TixPlus for API access documentation
