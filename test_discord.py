#!/usr/bin/env python3
"""Test script to verify Discord webhook setup."""
import asyncio
from src.config import Config
from src.notifier import DiscordNotifier
from src.parser import TicketInfo

async def test_discord():
    """Test Discord webhook functionality."""
    print("=" * 60)
    print("DISCORD WEBHOOK CONFIGURATION TEST")
    print("=" * 60)
    
    # Load config
    config = Config("config.yaml")
    
    # Check if Discord webhook is configured
    if not config.discord_webhook_url:
        print("\n✗ ERROR: Discord webhook URL not configured!")
        print("  Please set discord_webhook_url in config.yaml")
        return
    
    print(f"\n✓ Discord webhook configured")
    print(f"  URL: {config.discord_webhook_url[:50]}...")
    
    # Initialize Discord notifier
    notifier = DiscordNotifier(
        webhook_url=config.discord_webhook_url,
        timeout=config.http_timeout
    )
    
    # Test 1: Send simple message
    print("\n" + "=" * 60)
    print("TEST 1: SENDING SIMPLE MESSAGE")
    print("=" * 60)
    
    test_message = "🧪 Discord webhook test - Simple message"
    print(f"\nSending: {test_message}")
    
    try:
        success = await notifier.send_simple_message(test_message)
        if success:
            print("\n✓ SUCCESS! Simple message sent to Discord!")
            print("  Check your Discord channel to confirm you received it.")
        else:
            print("\n✗ FAILED: Could not send simple message")
            print("  Check that the webhook URL is correct and active")
            return
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        return
    
    # Test 2: Send formatted notification with sample ticket data
    print("\n" + "=" * 60)
    print("TEST 2: SENDING FORMATTED TICKET NOTIFICATION")
    print("=" * 60)
    
    # Create sample tickets
    sample_tickets = [
        TicketInfo(
            listing_id=99999,
            concert_id=1514,
            concert_name="オーストラリア - チャイニーズ・タイペイ",
            concert_date="2026-03-09 18:00:00",
            venue_name="東京ドーム",
            seat_type_name="エキサイトシートA1塁",
            ticket_count=2,
            total_price=45000,
            is_biddable=True,
            url="https://tradead.tixplus.jp/wbc2026/buy/bidding/listings/1514"
        ),
        TicketInfo(
            listing_id=99998,
            concert_id=1517,
            concert_name="日本 - チャイニーズ・タイペイ",
            concert_date="2026-03-10 19:00:00",
            venue_name="東京ドーム",
            seat_type_name="指定席B3塁",
            ticket_count=4,
            total_price=80000,
            is_biddable=True,
            url="https://tradead.tixplus.jp/wbc2026/buy/bidding/listings/1517"
        )
    ]
    
    print("\nSending formatted notification with 2 sample tickets...")
    
    try:
        success = await notifier.send_notification(sample_tickets)
        if success:
            print("\n✓ SUCCESS! Formatted notification sent to Discord!")
            print("  Check your Discord channel - you should see:")
            print("    - A rich embed with ticket details")
            print("    - Game names and dates")
            print("    - Seat types and prices")
            print("    - Clickable links to listings")
        else:
            print("\n✗ FAILED: Could not send formatted notification")
            return
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        return
    
    # Test 3: Send heartbeat message
    print("\n" + "=" * 60)
    print("TEST 3: SENDING HEARTBEAT MESSAGE")
    print("=" * 60)
    
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    heartbeat_message = f"💚 Heartbeat: Monitor is running (TEST)\n🕐 {timestamp}"
    
    print(f"\nSending: {heartbeat_message}")
    
    try:
        success = await notifier.send_simple_message(heartbeat_message)
        if success:
            print("\n✓ SUCCESS! Heartbeat message sent to Discord!")
        else:
            print("\n✗ FAILED: Could not send heartbeat message")
            return
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        return
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print("\n✓ All tests passed!")
    print("✓ Discord webhook is configured correctly")
    print("✓ The monitor can send notifications to Discord")
    print("\nYou should have received 3 messages in your Discord channel:")
    print("  1. Simple test message")
    print("  2. Formatted ticket notification with 2 sample tickets")
    print("  3. Heartbeat message")
    print("\nYour Discord setup is ready to use!")
    
    # Configuration info
    print("\n" + "=" * 60)
    print("CURRENT CONFIGURATION")
    print("=" * 60)
    print(f"✓ Polling interval: {config.polling_interval}s")
    print(f"✓ Heartbeat enabled: {config.heartbeat_enabled}")
    if config.heartbeat_enabled:
        print(f"✓ Heartbeat interval: {config.heartbeat_interval}s ({config.heartbeat_interval/60:.0f} minutes)")
    print(f"✓ Monitoring {len(config.api_endpoints)} game endpoints")

if __name__ == "__main__":
    asyncio.run(test_discord())
