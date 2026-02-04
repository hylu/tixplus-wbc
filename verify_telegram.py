"""Verify Telegram bot configuration and get updates."""
import asyncio
import aiohttp
import sys


async def verify_telegram(bot_token: str):
    """Verify bot token and show available chats."""
    print("=" * 60)
    print("Telegram Bot Verification")
    print("=" * 60)
    print()
    
    # Test 1: Check if bot token is valid
    print("Step 1: Verifying bot token...")
    url = f"https://api.telegram.org/bot{bot_token}/getMe"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get('ok'):
                        bot_info = data.get('result', {})
                        print(f"✓ Bot token is valid!")
                        print(f"  Bot name: {bot_info.get('first_name')}")
                        print(f"  Bot username: @{bot_info.get('username')}")
                    else:
                        print("✗ Bot token is invalid")
                        return
                else:
                    print(f"✗ Error: Status {response.status}")
                    return
    except Exception as e:
        print(f"✗ Error: {e}")
        return
    
    print()
    
    # Test 2: Get recent messages/chats
    print("Step 2: Checking for recent messages...")
    url = f"https://api.telegram.org/bot{bot_token}/getUpdates"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get('ok'):
                        updates = data.get('result', [])
                        
                        if not updates:
                            print("⚠ No messages found!")
                            print()
                            print("ACTION REQUIRED:")
                            print(f"1. Open Telegram and search for: @{bot_info.get('username')}")
                            print("2. Click 'START' or send any message to the bot")
                            print("3. Run this script again")
                            print()
                            return
                        
                        print(f"✓ Found {len(updates)} message(s)")
                        print()
                        print("Available Chat IDs:")
                        print("-" * 60)
                        
                        seen_chats = set()
                        for update in updates:
                            message = update.get('message', {})
                            chat = message.get('chat', {})
                            chat_id = chat.get('id')
                            chat_type = chat.get('type')
                            
                            if chat_id and chat_id not in seen_chats:
                                seen_chats.add(chat_id)
                                
                                if chat_type == 'private':
                                    first_name = chat.get('first_name', '')
                                    last_name = chat.get('last_name', '')
                                    username = chat.get('username', '')
                                    
                                    print(f"Chat ID: {chat_id}")
                                    print(f"  Type: Private chat")
                                    print(f"  Name: {first_name} {last_name}".strip())
                                    if username:
                                        print(f"  Username: @{username}")
                                    print()
                                
                                elif chat_type == 'group':
                                    title = chat.get('title', '')
                                    print(f"Chat ID: {chat_id}")
                                    print(f"  Type: Group")
                                    print(f"  Title: {title}")
                                    print()
                                
                                elif chat_type == 'supergroup':
                                    title = chat.get('title', '')
                                    print(f"Chat ID: {chat_id}")
                                    print(f"  Type: Supergroup")
                                    print(f"  Title: {title}")
                                    print()
                        
                        print("-" * 60)
                        print()
                        print("Use one of these Chat IDs in your config.yaml")
                        print("For private messages, use your personal Chat ID")
                        
                    else:
                        print("✗ Failed to get updates")
                else:
                    print(f"✗ Error: Status {response.status}")
    except Exception as e:
        print(f"✗ Error: {e}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        bot_token = sys.argv[1]
    else:
        # Try to read from config
        try:
            from src.config import Config
            config = Config("config.yaml")
            bot_token = config.telegram_bot_token
            
            if not bot_token:
                print("Error: No bot token provided")
                print()
                print("Usage:")
                print("  python verify_telegram.py YOUR_BOT_TOKEN")
                print()
                print("Or set it in config.yaml")
                sys.exit(1)
        except Exception as e:
            print(f"Error: {e}")
            print()
            print("Usage:")
            print("  python verify_telegram.py YOUR_BOT_TOKEN")
            sys.exit(1)
    
    asyncio.run(verify_telegram(bot_token))
