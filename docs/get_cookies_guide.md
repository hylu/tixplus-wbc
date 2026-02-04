# How to Get Fresh Cookies - Step by Step

## The Problem
Your `api_refresh.txt` is missing the Cookie header. Without cookies, the API returns 409 Conflict.

## Solution: Get Complete curl with Cookies

### Step 1: Open the Website
1. Open Chrome
2. Go to: https://tradead.tixplus.jp/wbc2026

### Step 2: Open DevTools
1. Press **F12** (or Cmd+Option+I on Mac)
2. Click the **Network** tab

### Step 3: Capture a Request
1. **Refresh the page** (F5)
2. In the Network tab, look for a request to `/listings/1514` or similar
3. Click on that request

### Step 4: Copy as cURL
1. **Right-click** on the request in the list
2. Select **"Copy" → "Copy as cURL (bash)"**
3. This copies the COMPLETE curl command with all headers AND cookies

### Step 5: Save to File
1. Open `api_refresh.txt` in your editor
2. **Replace everything** with the copied curl command
3. Save the file

### Step 6: Extract and Update
Run the extraction script:
```bash
cd /Users/hylu/Sync/tixplus-wbc
source venv/bin/activate
python extract_cookies.py
```

This will automatically update your `config.yaml` with the fresh cookies!

## What the Complete curl Should Look Like

```bash
curl 'https://tradead.tixplus.jp/wbc2026/buy/bidding/listings/1514' \
  -H 'accept: text/html, application/xhtml+xml' \
  -H 'accept-language: zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7' \
  -H 'cache-control: no-cache' \
  -H 'content-type: application/json' \
  -H 'cookie: __utma=...; __utmc=...; XSRF-TOKEN=...; _session=...; _ga=...' \  ← THIS LINE IS CRITICAL!
  -H 'pragma: no-cache' \
  -H 'priority: u=1, i' \
  -H 'referer: https://tradead.tixplus.jp/wbc2026' \
  -H 'sec-ch-ua: "..."' \
  -H 'sec-ch-ua-mobile: ?0' \
  -H 'sec-ch-ua-platform: "macOS"' \
  -H 'sec-fetch-dest: empty' \
  -H 'sec-fetch-mode: cors' \
  -H 'sec-fetch-site: same-origin' \
  -H 'user-agent: Mozilla/5.0 ...' \
  -H 'x-inertia: true' \
  -H 'x-inertia-version: ...' \
  -H 'x-requested-with: XMLHttpRequest' \
  -H 'x-xsrf-token: ...'
```

**The key line is:** `-H 'cookie: ...'` - This must be present!

## Alternative: Manual Cookie Extraction

If "Copy as cURL" doesn't work:

1. In DevTools Network tab, click on the request
2. Scroll down to **"Request Headers"** section
3. Find the **`cookie:`** header (it's very long)
4. **Copy the entire value** after `cookie:`
5. Find the **`x-xsrf-token:`** header
6. **Copy its value** too
7. Manually add to `api_refresh.txt`:

```bash
curl 'https://tradead.tixplus.jp/wbc2026/buy/bidding/listings/1514' \
  -H 'Cookie: PASTE_ENTIRE_COOKIE_VALUE_HERE' \
  -H 'X-XSRF-TOKEN: PASTE_TOKEN_HERE' \
  ... other headers ...
```

## Verify It Works

After updating, test with:
```bash
source venv/bin/activate
python debug_request.py
```

You should see:
- ✓ Status Code: 200 (not 409!)
- ✓ Content-Type: application/json (not text/html!)
- ✓ Response appears to be JSON!

## Troubleshooting

**Still getting 409?**
- Make sure you copied the ENTIRE cookie string (it's very long!)
- Make sure the curl was copied from a RECENT request (not an old one)
- Try accessing the website in your browser first to ensure you have a valid session

**Cookie line too short?**
- A valid cookie string is usually 500+ characters long
- It should contain: `XSRF-TOKEN=...` and `_session=...`
- If it's shorter, you didn't copy the complete value

**Need help?**
See [AUTHENTICATION.md](AUTHENTICATION.md) for more detailed instructions.
