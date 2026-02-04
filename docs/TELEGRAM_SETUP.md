# Telegram Setup Guide

Setting up Telegram notifications is easier than Discord! Just follow these 3 simple steps.

## Step 1: Create a Telegram Bot

1. Open Telegram and search for **@BotFather**
2. Start a chat and send: `/newbot`
3. Follow the prompts:
   - Give your bot a name (e.g., "WBC Ticket Monitor")
   - Give your bot a username (must end in 'bot', e.g., "wbc_ticket_monitor_bot")
4. **Copy the bot token** - it looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`

## Step 2: Get Your Chat ID

### Method A: Using @userinfobot (Easiest)

1. Search for **@userinfobot** in Telegram
2. Start a chat with it
3. It will immediately send you your **Chat ID** (a number like `123456789`)
4. **Copy this number**

### Method B: Using @RawDataBot

1. Search for **@RawDataBot** in Telegram
2. Send it any message
3. Look for `"id":` in the response - that's your Chat ID

### Method C: Manual Method

1. Start a chat with your bot (search for the username you created)
2. Send any message to your bot (e.g., "Hello")
3. Open this URL in your browser (replace `YOUR_BOT_TOKEN`):
   ```
   https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates
   ```
4. Look for `"chat":{"id":123456789` - that number is your Chat ID

## Step 3: Configure the Monitor

### Option A: Environment Variables (Recommended)

```bash
export TELEGRAM_BOT_TOKEN="123456789:ABCdefGHIjklMNOpqrsTUVwxyz"
export TELEGRAM_CHAT_ID="123456789"
```

### Option B: Edit config.yaml

```yaml
# Notification settings
telegram_bot_token: "123456789:ABCdefGHIjklMNOpqrsTUVwxyz"
telegram_chat_id: "123456789"
```

## Step 4: Test It!

```bash
cd /Users/hylu/Sync/tixplus-wbc
source venv/bin/activate
python test_telegram.py
```

You should receive a test message in your Telegram chat!

## Notification Format

When tickets are available, you'll receive a message like:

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

## Advantages of Telegram vs Discord

✅ **Easier setup** - No need to create a server or configure webhooks  
✅ **Mobile-first** - Better mobile notifications  
✅ **More reliable** - Direct bot API, no webhook intermediaries  
✅ **Simpler** - Just bot token + chat ID  
✅ **Free** - No rate limits for personal use  

## Troubleshooting

### Bot doesn't respond?
- Make sure you started a chat with your bot first
- Send at least one message to your bot before running the monitor

### Wrong Chat ID?
- Use @userinfobot to verify your Chat ID
- Make sure it's just the number, no quotes or extra characters

### "Unauthorized" error?
- Check your bot token is correct
- Make sure you copied the entire token including the colon

### Messages not arriving?
- Check you haven't blocked the bot
- Verify the Chat ID is correct
- Test with the test script first

## AWS Lambda Setup

For Lambda deployment, set environment variables:

1. Go to Lambda function → Configuration → Environment variables
2. Add:
   - Key: `TELEGRAM_BOT_TOKEN`, Value: your bot token
   - Key: `TELEGRAM_CHAT_ID`, Value: your chat ID

## Security Notes

🔒 **Keep your bot token secret** - It's like a password  
🔒 **Don't commit tokens to git** - Use environment variables  
🔒 **Chat ID is not sensitive** - It's just your user ID  

## Group Chat Support

Want notifications in a group chat?

1. Add your bot to the group
2. Make it an admin (or allow it to send messages)
3. Get the group Chat ID:
   - Send a message in the group
   - Use the getUpdates method (Step 2, Method C)
   - Group IDs are negative numbers (e.g., `-123456789`)
4. Use the group Chat ID in your config

## Multiple Recipients

To send to multiple people:
- Create a Telegram group
- Add all recipients
- Add your bot
- Use the group Chat ID

Or run multiple instances with different Chat IDs.

## Rate Limits

Telegram Bot API limits:
- 30 messages per second to different chats
- 1 message per second to the same chat

For this monitor (checks every 60 seconds), you're well within limits!

## Need Help?

Check the official Telegram Bot API documentation:
https://core.telegram.org/bots/api
