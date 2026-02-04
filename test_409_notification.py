"""Test script to verify 409 error notification works."""
import asyncio
from src.main import TicketMonitor


async def test_409_notification():
    """Test the 409 error notification system."""
    print("=" * 80)
    print("Testing 409 Error Notification System")
    print("=" * 80)
    print()
    
    # Initialize monitor
    print("1. Initializing ticket monitor...")
    monitor = TicketMonitor()
    print(f"   ✓ Monitor initialized")
    print(f"   ✓ Notifier type: {type(monitor.notifier).__name__ if monitor.notifier else 'None'}")
    print()
    
    # Test the error callback directly
    print("2. Testing error callback...")
    monitor._handle_api_error(409, "Test authentication error")
    print("   ✓ Error callback triggered")
    print()
    
    # Wait a moment for the async notification to be sent
    print("3. Waiting for notification to be sent...")
    await asyncio.sleep(2)
    print("   ✓ Done")
    print()
    
    print("=" * 80)
    print("Test Complete!")
    print("=" * 80)
    print()
    print("Check your Telegram/Discord for the notification.")
    print("If you didn't receive it, check:")
    print("  1. Your notifier is configured in config.yaml")
    print("  2. The bot token and chat ID are correct")
    print("  3. The logs: tail -f logs/ticket_monitor.log")
    print()


if __name__ == "__main__":
    asyncio.run(test_409_notification())
