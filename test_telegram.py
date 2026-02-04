"""Test script for Telegram notifications."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.config import Config
from src.notifier import TelegramNotifier
from src.parser import TicketInfo


async def test_telegram():
    """Test Telegram notification."""
    print("=" * 60)
    print("Telegram Notification Test")
    print("=" * 60)
    print()
    
    try:
        config = Config("config.yaml")
        
        # Check if Telegram is configured
        if not config.telegram_bot_token:
            print("❌ TELEGRAM_BOT_TOKEN not configured")
            print()
            print("Please set it in config.yaml or as environment variable:")
            print("  export TELEGRAM_BOT_TOKEN='your_bot_token'")
            print()
            print("See TELEGRAM_SETUP.md for detailed instructions")
            return 1
        
        if not config.telegram_chat_id:
            print("❌ TELEGRAM_CHAT_ID not configured")
            print()
            print("Please set it in config.yaml or as environment variable:")
            print("  export TELEGRAM_CHAT_ID='your_chat_id'")
            print()
            print("See TELEGRAM_SETUP.md for detailed instructions")
            return 1
        
        print(f"✓ Bot Token: {config.telegram_bot_token[:20]}...")
        print(f"✓ Chat ID: {config.telegram_chat_id}")
        print()
        
        # Initialize notifier
        notifier = TelegramNotifier(
            bot_token=config.telegram_bot_token,
            chat_id=config.telegram_chat_id
        )
        
        # Test 1: Simple message
        print("Test 1: Sending simple test message...")
        success = await notifier.send_simple_message(
            "🧪 Test message from WBC Ticket Monitor!\n\n"
            "If you see this, Telegram notifications are working correctly! ✅"
        )
        
        if success:
            print("✓ Simple message sent successfully!")
        else:
            print("✗ Failed to send simple message")
            print("  Check your bot token and chat ID")
            return 1
        
        print()
        
        # Test 2: Formatted ticket notification
        print("Test 2: Sending sample ticket notification...")
        
        # Create sample tickets
        sample_tickets = [
            TicketInfo(
                listing_id=12345,
                concert_id=1517,
                concert_name="日本 - チャイニーズ・タイペイ",
                concert_date="2026-03-06",
                venue_name="東京ドーム",
                seat_type_name="エキサイトEASY１塁",
                ticket_count=3,
                total_price=45000,
                is_biddable=True,
                url="https://tradead.tixplus.jp/wbc2026/buy/bidding/listings/1517"
            ),
            TicketInfo(
                listing_id=12346,
                concert_id=1517,
                concert_name="日本 - チャイニーズ・タイペイ",
                concert_date="2026-03-06",
                venue_name="東京ドーム",
                seat_type_name="プレミアムシート",
                ticket_count=2,
                total_price=80000,
                is_biddable=True,
                url="https://tradead.tixplus.jp/wbc2026/buy/bidding/listings/1517"
            )
        ]
        
        success = await notifier.send_notification(sample_tickets)
        
        if success:
            print("✓ Ticket notification sent successfully!")
        else:
            print("✗ Failed to send ticket notification")
            return 1
        
        print()
        print("=" * 60)
        print("✅ All tests passed!")
        print("=" * 60)
        print()
        print("Check your Telegram chat - you should have received 2 messages:")
        print("  1. A simple test message")
        print("  2. A sample ticket notification")
        print()
        print("If you received both messages, Telegram is configured correctly!")
        print("You can now run the monitor with: python -m src.main")
        print()
        
        return 0
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(test_telegram()))
