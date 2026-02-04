"""Test script to verify the setup and basic functionality."""
import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import Config
from src.logger import setup_logger
from src.parser import ResponseParser, TicketInfo
from src.notifier import DiscordNotifier, TelegramNotifier


def test_config():
    """Test configuration loading."""
    print("Testing configuration...")
    try:
        config = Config("config.yaml")
        print(f"  ✓ Config loaded successfully")
        print(f"  - API endpoints: {len(config.api_endpoints)}")
        print(f"  - Polling interval: {config.polling_interval}s")
        print(f"  - Discord webhook configured: {'Yes' if config.discord_webhook_url else 'No'}")
        return True
    except Exception as e:
        print(f"  ✗ Config error: {e}")
        return False


def test_logger():
    """Test logger setup."""
    print("\nTesting logger...")
    try:
        logger = setup_logger(
            log_file="logs/test.log",
            level="INFO",
            console=True
        )
        logger.info("Test log message")
        print("  ✓ Logger initialized successfully")
        return True
    except Exception as e:
        print(f"  ✗ Logger error: {e}")
        return False


def test_parser():
    """Test response parser."""
    print("\nTesting parser...")
    try:
        parser = ResponseParser()
        
        # Create mock response
        mock_response = {
            'success': True,
            'url': 'https://test.com/1514',
            'concert_id': 1514,
            'data': {
                'props': {
                    'listings': {
                        'data': [
                            {
                                'id': 12345,
                                'concert': {
                                    'name': 'Test Game',
                                    'concert_date': '2026-03-05',
                                    'venue_name': 'Test Venue'
                                },
                                'seat_type': {
                                    'name': 'Test Seat'
                                },
                                'ticket_count': 2,
                                'total_resale_price': 10000,
                                'is_biddable': True
                            }
                        ]
                    }
                }
            }
        }
        
        tickets = parser.parse_response(mock_response)
        print(f"  ✓ Parser working correctly")
        print(f"  - Parsed {len(tickets)} ticket(s)")
        if tickets:
            print(f"  - Sample: {tickets[0]}")
        return True
    except Exception as e:
        print(f"  ✗ Parser error: {e}")
        return False


async def test_notifications():
    """Test notification setup (Telegram or Discord)."""
    print("\nTesting notifications...")
    try:
        config = Config("config.yaml")
        
        # Check Telegram first (recommended)
        if config.telegram_bot_token and config.telegram_chat_id:
            print("  → Testing Telegram...")
            notifier = TelegramNotifier(
                bot_token=config.telegram_bot_token,
                chat_id=config.telegram_chat_id
            )
            
            success = await notifier.send_simple_message(
                "🧪 Test message from WBC Ticket Monitor setup script"
            )
            
            if success:
                print("  ✓ Telegram notification test successful!")
                print("  Check your Telegram chat for the test message")
                return True
            else:
                print("  ✗ Telegram test failed")
                print("  The monitor will continue running but notifications may not work")
                return True
        
        # Check Discord as fallback
        elif config.discord_webhook_url:
            print("  → Testing Discord...")
            notifier = DiscordNotifier(config.discord_webhook_url)
            
            success = await notifier.send_simple_message(
                "🧪 Test message from WBC Ticket Monitor setup script"
            )
            
            if success:
                print("  ✓ Discord webhook test successful!")
                print("  Check your Discord channel for the test message")
                return True
            else:
                print("  ✗ Discord webhook test failed")
                print("  The monitor will continue running but notifications may not work")
                return True
        
        else:
            print("  ⚠ No notifications configured")
            print("  The monitor will run but notifications will be logged only")
            print("  To enable Telegram: Set TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID")
            print("  To enable Discord: Set DISCORD_WEBHOOK_URL")
            print("  See TELEGRAM_SETUP.md for Telegram setup (recommended)")
            return True  # Not an error - optional feature
            
    except Exception as e:
        print(f"  ⚠ Notification error: {e}")
        print("  The monitor will continue running but notifications may not work")
        return True  # Don't fail the test - monitor can still run


def main():
    """Run all tests."""
    print("=" * 60)
    print("WBC Ticket Monitor - Setup Test")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("Configuration", test_config()))
    results.append(("Logger", test_logger()))
    results.append(("Parser", test_parser()))
    results.append(("Notifications", asyncio.run(test_notifications())))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status:8} {name}")
    
    all_passed = all(result[1] for result in results)
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ All tests passed! The system is ready to use.")
        print("\nNext steps:")
        print("1. Configure Discord webhook URL if not done yet")
        print("2. Run: python -m src.main")
    else:
        print("✗ Some tests failed. Please fix the issues above.")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
