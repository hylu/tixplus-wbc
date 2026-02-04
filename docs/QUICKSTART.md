# Quick Start Guide

Get the WBC Ticket Monitor running in 5 minutes!

## Step 1: Install Python Dependencies

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Set Up Notifications (Optional)

**Note:** This step is optional! The monitor can run without notifications and will log tickets to the log file instead.

### Option A: Telegram (Recommended - Easier!)

1. Open Telegram and message **@BotFather**
2. Send `/newbot` and follow the prompts
3. **Copy the bot token** you receive
4. Message **@userinfobot** to get your **Chat ID**
5. Set environment variables:

```bash
export TELEGRAM_BOT_TOKEN="your_bot_token"
export TELEGRAM_CHAT_ID="your_chat_id"
```

📖 **Detailed guide:** See [TELEGRAM_SETUP.md](TELEGRAM_SETUP.md)

### Option B: Discord

1. Open Discord → Server Settings → Integrations → Webhooks
2. Create webhook and copy URL
3. Set environment variable:

```bash
export DISCORD_WEBHOOK_URL="your_webhook_url"
```

### Option C: Skip Notifications (Testing)

Leave both empty - tickets will be logged to `logs/ticket_monitor.log`

## Step 4: Configure Authentication

The TixPlus API requires authentication cookies. You need to extract them from your browser:

**Quick Steps:**
1. Open Chrome and go to https://tradead.tixplus.jp/wbc2026
2. Press `F12` to open DevTools → Network tab
3. Refresh the page, click any request
4. Copy the `cookie` and `x-xsrf-token` headers
5. Update `config.yaml`:
   ```yaml
   headers:
     # ... other headers ...
     cookie: "PASTE_YOUR_COOKIES_HERE"
     x-xsrf-token: "PASTE_YOUR_TOKEN_HERE"
     x-inertia: "true"
     x-requested-with: "XMLHttpRequest"
   ```

📖 **Detailed guide:** See [AUTHENTICATION.md](AUTHENTICATION.md)

## Step 5: Test the Setup

```bash
python test_setup.py
```

This will verify:
- Configuration is valid
- Logger works
- Parser works
- Discord webhook is reachable

You should see a test message in your Discord channel (if configured)!

## Step 6: Run the Monitor

```bash
python -m src.main
```

The monitor will:
- ✅ Check 6 ticket endpoints every 60 seconds
- ✅ Send Discord notifications when tickets are available
- ✅ Log all activity to `logs/ticket_monitor.log`
- ✅ Remember which tickets it already notified you about

## Stop the Monitor

Press `Ctrl+C` to stop.

## What's Next?

### Run in Background (macOS/Linux)
```bash
nohup python -m src.main > monitor.out 2>&1 &
```

### Deploy to AWS Lambda (24/7 Cloud Monitoring)
See the full [README.md](../README.md) for detailed AWS Lambda deployment instructions.

### Customize Settings
Edit `config.yaml` to change:
- Polling interval (default: 60 seconds)
- Logging level (INFO, DEBUG, WARNING, ERROR)
- HTTP timeout and retry settings

## Troubleshooting

**No Discord message received during test?**
- If you skipped Discord setup, this is expected - check `logs/ticket_monitor.log` instead
- Double-check your webhook URL if you configured one
- Make sure you copied the entire URL
- Try pasting the URL in a browser - you should see a JSON response

**Getting 409 Conflict errors?**
- You need to add authentication cookies to config.yaml
- See [AUTHENTICATION.md](AUTHENTICATION.md) for detailed instructions
- Cookies expire and need to be refreshed periodically

**Import errors?**
- Make sure you activated the virtual environment
- Run `pip install -r requirements.txt` again

**Permission denied?**
- Make sure you have write permissions in the project directory
- The app needs to create `logs/` folder and `state.json` file

## Need Help?

Check the full [README.md](../README.md) for:
- Detailed configuration options
- AWS Lambda deployment guide
- Advanced usage examples
- Complete troubleshooting guide
