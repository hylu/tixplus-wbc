# Final Cookie Troubleshooting Guide

## Current Status
You're getting **409 Conflict** errors even with fresh cookies. This means the API requires authentication.

## Solution: Get Cookies from LOGGED-IN Session

### Step 1: Log In First! ⚠️
1. Open Chrome
2. Go to: https://tradead.tixplus.jp/wbc2026
3. **LOG IN to your TixPlus account** (if you have one)
4. Make sure you can see the ticket listings page

### Step 2: Get Cookies WHILE LOGGED IN
1. With the page open (and logged in), press **F12**
2. Go to **Network** tab
3. **Refresh the page** (F5)
4. Find a request to `/listings/1514`
5. Click on it
6. Scroll to **"Request Headers"**
7. Copy these TWO values:
   - `cookie:` (the entire long string)
   - `x-xsrf-token:` (the entire token)

### Step 3: Update Config Immediately
The cookies expire quickly, so update your config.yaml RIGHT AWAY after copying:

```yaml
headers:
  # ... other headers ...
  x-xsrf-token: "PASTE_TOKEN_HERE"
  cookie: "PASTE_ENTIRE_COOKIE_STRING_HERE"
  x-inertia: "true"
  x-requested-with: "XMLHttpRequest"
```

### Step 4: Test Immediately
```bash
cd /Users/hylu/Sync/tixplus-wbc
source venv/bin/activate
python debug_request.py
```

You should see:
- ✓ Status Code: 200 (not 409!)
- ✓ Content-Type: application/json

## Alternative: The API Might Not Support Automation

If you continue getting 409 errors even with fresh logged-in cookies, it's possible that:

1. **The API blocks automated access** - Some sites detect and block non-browser requests
2. **Additional security measures** - The site might use additional tokens or checks
3. **Rate limiting** - Too many requests might trigger blocks

### Workaround Options:

#### Option A: Browser Automation (Selenium/Playwright)
Instead of direct API calls, use a real browser:
- Maintains full session automatically
- Handles all cookies and tokens
- Looks like a real user
- More complex but more reliable

#### Option B: Manual Monitoring
- Keep a browser tab open
- Use browser extensions for notifications
- Less automated but works

#### Option C: Contact TixPlus
- Ask if they have an official API
- Request API access for monitoring
- Get proper authentication method

## Quick Test: Can You Access the API in Browser?

Try this in your browser console (F12 → Console tab):

```javascript
fetch('https://tradead.tixplus.jp/wbc2026/buy/bidding/listings/1514', {
  headers: {
    'x-inertia': 'true',
    'x-requested-with': 'XMLHttpRequest'
  }
})
.then(r => r.json())
.then(d => console.log('Success!', d))
.catch(e => console.error('Error:', e));
```

If this works in the browser console but not in Python, it confirms the API is blocking automated access.

## Next Steps

1. **Try getting cookies while logged in** (if you haven't already)
2. **Test immediately** after copying (cookies expire fast)
3. If still failing, the API likely blocks automation
4. Consider browser automation approach instead

## Need Help?

If you're still stuck:
1. Can you access the listings page in your browser?
2. Do you have a TixPlus account?
3. Are you logged in when copying cookies?
4. How quickly are you testing after copying cookies?

These answers will help determine the best solution.
