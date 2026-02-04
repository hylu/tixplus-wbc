# WBC 2026 Ticket Availability Monitor

Automated monitoring system for WBC 2026 ticket availability on TixPlus. Checks multiple game listings every minute and sends Discord notifications when tickets become available for bidding.

## Features

- ✅ **Concurrent API Monitoring** - Fetches data from 6 endpoints simultaneously
- ✅ **Smart Notifications** - Only notifies about new available tickets (prevents duplicates)
- ✅ **Telegram & Discord Support** - Send notifications to Telegram or Discord
- ✅ **🆕 409 Error Alerts** - Automatic notifications when authentication expires
- ✅ **Heartbeat Monitoring** - Periodic "I'm alive" messages to confirm monitor is running
- ✅ **Retry Logic** - Automatic retry with exponential backoff for failed requests
- ✅ **Rich Messages** - Formatted notifications with game names, dates, prices, and direct links
- ✅ **State Management** - Tracks notified tickets to avoid spam
- ✅ **Detailed Logging** - Rotating log files with configurable verbosity
- ✅ **Flexible Deployment** - Run locally or deploy to AWS Lambda
- ✅ **Easy Configuration** - YAML config file with environment variable support

## Project Structure

```
tixplus-wbc/
├── src/
│   ├── __init__.py
│   ├── main.py              # Main orchestrator and scheduler
│   ├── config.py            # Configuration management
│   ├── api_client.py        # Async API client with retry logic
│   ├── parser.py            # Response parser
│   ├── notifier.py          # Discord webhook notifier
│   ├── state_manager.py     # State tracking
│   └── logger.py            # Logging setup
├── config.yaml              # Configuration file
├── requirements.txt         # Python dependencies
├── lambda_function.py       # AWS Lambda handler
├── README.md               # This file
└── .gitignore
```

## Prerequisites

- Python 3.9 or higher
- **Telegram Bot** (recommended - see [docs/TELEGRAM_SETUP.md](docs/TELEGRAM_SETUP.md)) OR Discord webhook
- (Optional) AWS account for Lambda deployment

## Getting Started

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd tixplus-wbc
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure

```bash
# Copy example config
cp config.example.yaml config.yaml

# Edit config.yaml and fill in:
# - Your Telegram bot token and chat ID (see docs/TELEGRAM_SETUP.md)
# - OR your Discord webhook URL
# - Your authentication cookies (see docs/AUTHENTICATION.md)
```

**Important**: You must obtain your own credentials:
- **Telegram**: Follow [docs/TELEGRAM_SETUP.md](docs/TELEGRAM_SETUP.md) to create a bot
- **Authentication**: Follow [docs/AUTHENTICATION.md](docs/AUTHENTICATION.md) to extract cookies

## Quick Start - Local Execution

### 1. Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Notifications (Optional)

**Note:** Notifications are optional. The monitor will run without them and log tickets to the log file instead.

#### Option A: Telegram (Recommended - Easier!)

See [docs/TELEGRAM_SETUP.md](docs/TELEGRAM_SETUP.md) for detailed setup instructions.

Quick setup:
```bash
export TELEGRAM_BOT_TOKEN="your_bot_token_from_botfather"
export TELEGRAM_CHAT_ID="your_chat_id"
```

Or edit `config.yaml`:
```yaml
telegram_bot_token: "your_bot_token"
telegram_chat_id: "your_chat_id"
```

#### Option B: Discord Webhook

```bash
export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/YOUR_WEBHOOK_URL"
```

Or edit `config.yaml`:
```yaml
discord_webhook_url: "https://discord.com/api/webhooks/YOUR_WEBHOOK_URL"
```

### 3. Run the Monitor

```bash
# Run continuously (checks every 60 seconds)
python -m src.main

# Or run a single check
python -c "import asyncio; from src.main import TicketMonitor; asyncio.run(TicketMonitor().run_once())"
```

The monitor will:
- Check all 6 API endpoints every minute
- Log activity to `logs/ticket_monitor.log`
- Send Discord notifications when new tickets are available
- Track notified tickets in `state.json`

### 4. Stop the Monitor

Press `Ctrl+C` to gracefully stop the monitor.

## AWS Lambda Deployment (Cloud) - ⚠️ Unverified

**Note**: Lambda deployment has not been fully tested yet. Use at your own risk.

Deploy to AWS Lambda for 24/7 monitoring without running a local server. Lambda is cost-effective and runs within the free tier for this use case.

### Step 1: Prepare Deployment Package

```bash
# Create a deployment directory
mkdir lambda_package
cd lambda_package

# Copy source code
cp -r ../src .
cp ../lambda_function.py .
cp ../config.yaml .

# Install dependencies into the package directory
pip install -r ../requirements.txt -t .

# Create ZIP file
zip -r ../lambda_package.zip .
cd ..
```

### Step 2: Create Lambda Function

1. **Go to AWS Lambda Console**: https://console.aws.amazon.com/lambda/
2. **Click "Create function"**
3. **Configure function**:
   - Function name: `wbc-ticket-monitor`
   - Runtime: `Python 3.11`
   - Architecture: `x86_64`
   - Click "Create function"

### Step 3: Upload Code

1. In the function page, go to "Code" tab
2. Click "Upload from" → ".zip file"
3. Upload `lambda_package.zip`
4. Click "Save"

### Step 4: Configure Environment Variables

1. Go to "Configuration" → "Environment variables"
2. Click "Edit" → "Add environment variable"
3. Add:
   - Key: `DISCORD_WEBHOOK_URL`
   - Value: Your Discord webhook URL
4. Click "Save"

### Step 5: Adjust Function Settings

1. Go to "Configuration" → "General configuration"
2. Click "Edit"
3. Set:
   - Memory: `256 MB` (sufficient for this task)
   - Timeout: `1 minute`
4. Click "Save"

### Step 6: Create EventBridge Trigger

1. In the Lambda function page, click "Add trigger"
2. Select "EventBridge (CloudWatch Events)"
3. Create new rule:
   - Rule name: `wbc-ticket-check-every-minute`
   - Rule type: `Schedule expression`
   - Schedule expression: `rate(1 minute)`
4. Click "Add"

### Step 7: Test the Function

1. Go to "Test" tab
2. Create new test event:
   - Event name: `TestEvent`
   - Template: `hello-world`
3. Click "Test"
4. Check CloudWatch Logs for output

### Cost Estimate

With AWS Lambda free tier:
- **Requests**: ~43,200 per month (1 per minute)
- **Free tier**: 1M requests/month
- **Cost**: $0 (within free tier)

After free tier:
- ~$0.01 per month

## Configuration

### config.yaml

```yaml
# API endpoints to monitor (already configured)
api_endpoints:
  - url: "https://tradead.tixplus.jp/wbc2026/buy/bidding/listings/1514"
    concert_id: 1514
    name: "Australia vs Chinese Taipei"
  # ... more endpoints

# Notification settings (choose one)
telegram_bot_token: ""  # Get from @BotFather on Telegram
telegram_chat_id: ""    # Your chat ID (get from @userinfobot)
discord_webhook_url: "" # Or use Discord webhook

# Check interval in seconds
polling_interval: 60

# Heartbeat settings (periodic "I'm alive" messages)
heartbeat:
  enabled: true
  interval: 1800  # Send heartbeat every 30 minutes

# HTTP settings
http:
  timeout: 30
  max_retries: 3
  retry_backoff: 2.0

# Logging
logging:
  level: "INFO"  # DEBUG, INFO, WARNING, ERROR
  file: "logs/ticket_monitor.log"
  max_bytes: 10485760  # 10MB
  backup_count: 5
```

### Environment Variables

- `DISCORD_WEBHOOK_URL` - Discord webhook URL (overrides config.yaml)
- `LOG_LEVEL` - Logging level (overrides config.yaml)
- `CONFIG_PATH` - Path to config file (default: config.yaml)

## Setting Up Notifications

### Telegram (Recommended)

See [docs/TELEGRAM_SETUP.md](docs/TELEGRAM_SETUP.md) for complete instructions.

**Quick steps:**
1. Message @BotFather on Telegram, create a bot
2. Get your Chat ID from @userinfobot
3. Set environment variables or edit config.yaml

### Discord

1. Open Discord and go to your server
2. Go to Server Settings → Integrations → Webhooks
3. Click "New Webhook"
4. Name it (e.g., "WBC Ticket Monitor")
5. Select the channel for notifications
6. Click "Copy Webhook URL"
7. Use this URL in your configuration

## Notification Format

### Telegram

When tickets are available, you'll receive a Telegram message like:

```
🎉 Available Tickets Found!
Found 2 available ticket listing(s)

🎫 日本 - チャイニーズ・タイペイ (2026-03-06)
Venue: 東京ドーム

• エキサイトEASY１塁
  3 tickets - ¥45,000
  View Listing

• プレミアムシート
  2 tickets - ¥80,000
  View Listing
```

### Discord

When tickets are available, you'll receive a Discord message like:

```
🎉 Available Tickets Found!
Found 2 available ticket listing(s)

🎫 日本 - チャイニーズ・タイペイ (2026-03-06)
• エキサイトEASY１塁
  3 tickets - ¥45,000
  View Listing

• プレミアムシート
  2 tickets - ¥80,000
  View Listing
```

## Heartbeat Feature

The monitor can send periodic "I'm alive" messages to confirm it's still running. This is useful for long-running monitors.

**Configuration** (in `config.yaml`):
```yaml
heartbeat:
  enabled: true
  interval: 1800  # Send heartbeat every 1800 seconds (30 minutes)
```

**Heartbeat Message Example**:
```
💚 Heartbeat: Monitor is running (uptime: 30 min)
🕐 2026-02-04 13:42:08
```

See [docs/HEARTBEAT_FEATURE.md](docs/HEARTBEAT_FEATURE.md) for detailed documentation.

## Troubleshooting

### HTTP 409 Conflict errors

**🆕 Automatic Notifications:** The monitor now automatically detects 409 errors and sends you a notification with instructions! See [docs/ERROR_NOTIFICATIONS.md](docs/ERROR_NOTIFICATIONS.md) for details.

If you see `HTTP error fetching ...: 409, message='Conflict'` in the logs, this means the API requires authentication cookies that are missing or expired.

**Solution:** Update your cookies in `config.yaml`. See [docs/AUTHENTICATION.md](docs/AUTHENTICATION.md) for detailed instructions on how to:
1. Extract cookies from your browser
2. Update the config file
3. Handle cookie expiration

**Quick fix:**
1. Open Chrome DevTools (F12) on https://tradead.tixplus.jp/wbc2026
2. Network tab → Refresh page → Click any request → Copy as cURL
3. Save to `api_refresh.txt`
4. Run `python extract_cookies.py` to extract headers (including `x-inertia-version`)
5. Copy headers from `extracted_config.yaml` to `config.yaml`

### Monitor runs without Discord webhook

The monitor will continue to run even if Discord webhook is not configured. Available tickets will be logged to `logs/ticket_monitor.log` instead. This allows you to:
- Test the monitor without setting up Discord first
- Use the monitor with alternative notification methods
- Debug ticket detection before enabling notifications

### No notifications received

1. **Check Discord webhook URL**: Verify it's correct in config or environment variable
2. **Check logs**: Look at `logs/ticket_monitor.log` for errors and ticket information
3. **Test webhook**: Use the test command below
4. **Check state.json**: Delete it to reset notification tracking

### Test Discord webhook

```bash
python -c "
import asyncio
from src.notifier import DiscordNotifier
from src.config import Config

async def test():
    config = Config()
    notifier = DiscordNotifier(config.discord_webhook_url)
    success = await notifier.send_simple_message('Test message from WBC monitor!')
    print('Success!' if success else 'Failed!')

asyncio.run(test())
"
```

### Lambda function timing out

- Increase timeout in Lambda configuration (max 15 minutes)
- Check CloudWatch Logs for specific errors
- Verify network connectivity to TixPlus API

### API requests failing

- Check if TixPlus API is accessible
- Verify headers in config.yaml are up to date
- Check CloudWatch Logs (Lambda) or local logs for error details

## Monitoring and Logs

### Local Logs

Logs are written to `logs/ticket_monitor.log` with automatic rotation:
- Maximum file size: 10MB
- Backup files: 5
- Format: `YYYY-MM-DD HH:MM:SS - LEVEL - MESSAGE`

### Lambda Logs

View logs in CloudWatch:
1. Go to Lambda function
2. Click "Monitor" → "View logs in CloudWatch"
3. Select the latest log stream

## State Management

The monitor tracks notified tickets in `state.json` to prevent duplicate notifications:
- Stores listing IDs and notification timestamps
- Automatically cleans up entries older than 7 days
- Safe to delete if you want to reset (will re-notify all available tickets)

## Advanced Usage

### Run a single check

```bash
python -c "import asyncio; from src.main import TicketMonitor; asyncio.run(TicketMonitor().run_once())"
```

### Use custom config file

```bash
python -m src.main /path/to/custom-config.yaml
```

### Change polling interval

Edit `config.yaml`:
```yaml
polling_interval: 120  # Check every 2 minutes
```

### Enable debug logging

Edit `config.yaml`:
```yaml
logging:
  level: "DEBUG"
```

Or set environment variable:
```bash
export LOG_LEVEL=DEBUG
```

## Development

### Project Dependencies

- `aiohttp` - Async HTTP client for concurrent API requests
- `PyYAML` - YAML configuration file parsing
- `python-dateutil` - Date/time utilities
- `tenacity` - Retry logic with exponential backoff

### Code Structure

- **src/main.py** - Main orchestrator, runs the monitoring loop
- **src/api_client.py** - Handles HTTP requests with retry logic
- **src/parser.py** - Parses API responses and extracts ticket data
- **src/notifier.py** - Sends Discord webhook notifications
- **src/state_manager.py** - Tracks notification state
- **src/config.py** - Configuration management
- **src/logger.py** - Logging setup

## Security Notes

- **Never commit** your Discord webhook URL to version control
- Use environment variables for sensitive data
- The `.gitignore` file excludes `config.local.yaml` for local overrides
- Lambda environment variables are encrypted at rest

## License

This project is for personal use. Please respect TixPlus terms of service and rate limits.

## Support

For issues or questions:
1. Check the logs for error messages
2. Review the troubleshooting section
3. Verify your configuration matches the examples

## Changelog

### Version 1.0.0
- Initial release
- Support for 6 WBC game endpoints
- Discord webhook notifications
- Local and AWS Lambda deployment
- State management and duplicate prevention
- Retry logic and error handling
