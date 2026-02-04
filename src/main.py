"""Main entry point for the WBC ticket monitor."""
import asyncio
import signal
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime

from .config import Config
from .logger import setup_logger, get_logger
from .api_client import APIClient
from .parser import ResponseParser
from .state_manager import StateManager
from .notifier import DiscordNotifier, TelegramNotifier


class TicketMonitor:
    """Main ticket monitoring orchestrator."""
    
    def __init__(self, config_path: str = "config.yaml"):
        """Initialize ticket monitor.
        
        Args:
            config_path: Path to configuration file
        """
        # Load configuration
        self.config = Config(config_path)
        self.config.validate()
        
        # Setup logger
        self.logger = setup_logger(
            log_file=self.config.logging_file,
            level=self.config.logging_level,
            max_bytes=self.config.logging_max_bytes,
            backup_count=self.config.logging_backup_count
        )
        
        # Initialize components (will set error_callback after notifier is created)
        self.api_client = None
        
        self.parser = ResponseParser()
        
        self.state_manager = StateManager(
            state_file=self.config.state_file,
            cleanup_days=self.config.state_cleanup_days
        )
        
        # Initialize notifier (Telegram or Discord)
        if self.config.telegram_bot_token and self.config.telegram_chat_id:
            self.notifier = TelegramNotifier(
                bot_token=self.config.telegram_bot_token,
                chat_id=self.config.telegram_chat_id,
                timeout=self.config.http_timeout
            )
            self.logger.info("Telegram notifier enabled")
        elif self.config.discord_webhook_url:
            self.notifier = DiscordNotifier(
                webhook_url=self.config.discord_webhook_url,
                timeout=self.config.http_timeout
            )
            self.logger.info("Discord notifier enabled")
        else:
            self.notifier = None
            self.logger.warning(
                "No notifier configured - notifications disabled. "
                "Set TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID or DISCORD_WEBHOOK_URL"
            )
        
        # Now initialize API client with error callback and rate limiting
        self.api_client = APIClient(
            headers=self.config.headers,
            timeout=self.config.http_timeout,
            max_retries=self.config.http_max_retries,
            retry_backoff=self.config.http_retry_backoff,
            error_callback=self._handle_api_error,
            rate_limit_enabled=self.config.rate_limiting_enabled,
            rate_limit_delay=self.config.rate_limiting_delay,
            rate_limit_randomize=self.config.rate_limiting_randomize,
            rate_limit_max_per_minute=self.config.rate_limiting_max_per_minute
        )
        
        self.running = False
        self.last_heartbeat_time = None
        self.logger.info("Ticket monitor initialized")
    
    def _handle_api_error(self, status_code: int, message: str) -> None:
        """Handle API errors (called by APIClient).
        
        Args:
            status_code: HTTP status code
            message: Error message
        """
        if status_code == 403:
            # Check if we should notify (throttle to avoid spam)
            if self.api_client.should_notify_403():
                self.logger.warning(f"403 Forbidden detected: {message}")
                # Schedule notification in background
                asyncio.create_task(self._send_403_notification())
                self.api_client.mark_403_notified()
        elif status_code == 409:
            # Check if we should notify (throttle to avoid spam)
            if self.api_client.should_notify_409():
                self.logger.warning(f"409 Conflict detected: {message}")
                # Schedule notification in background
                asyncio.create_task(self._send_409_notification())
                self.api_client.mark_409_notified()
    
    async def _send_409_notification(self) -> None:
        """Send notification about 409 authentication error."""
        if not self.notifier:
            return
        
        try:
            message = (
                "⚠️ **Authentication Error Detected**\n\n"
                "The ticket monitor encountered a **409 Conflict** error. "
                "This usually means your authentication cookies have expired.\n\n"
                "**Action Required:**\n"
                "1. Open Chrome DevTools on https://tradead.tixplus.jp/wbc2026\n"
                "2. Copy fresh cookies from Network tab\n"
                "3. Update your `config.yaml` file\n"
                "4. Restart the monitor\n\n"
                "See `AUTHENTICATION.md` for detailed instructions.\n\n"
                "⏰ You will receive this notification at most once per hour."
            )
            
            await self.notifier.send_simple_message(message)
            self.logger.info("Sent 409 error notification")
            
        except Exception as e:
            self.logger.error(f"Failed to send 409 notification: {e}")
    
    async def _send_403_notification(self) -> None:
        """Send notification about 403 rate limiting error."""
        if not self.notifier:
            return
        
        try:
            message = (
                "🚫 **Rate Limiting Detected**\n\n"
                "The ticket monitor encountered a **403 Forbidden** error. "
                "This means the server is blocking requests due to rate limiting.\n\n"
                "**Recommended Actions:**\n"
                "1. Increase `polling_interval` in `config.yaml` (currently: "
                f"{self.config.polling_interval}s)\n"
                "2. Increase `rate_limiting.delay_between_requests` (currently: "
                f"{self.config.rate_limiting_delay}s)\n"
                "3. Wait a few minutes before restarting the monitor\n\n"
                "**Current Settings:**\n"
                f"- Polling interval: {self.config.polling_interval}s\n"
                f"- Request delay: {self.config.rate_limiting_delay}s\n"
                f"- Rate limiting: {'enabled' if self.config.rate_limiting_enabled else 'disabled'}\n\n"
                "The monitor will automatically apply exponential backoff and continue.\n\n"
                "⏰ You will receive this notification at most once per hour."
            )
            
            await self.notifier.send_simple_message(message)
            self.logger.info("Sent 403 error notification")
            
        except Exception as e:
            self.logger.error(f"Failed to send 403 notification: {e}")
    
    async def check_tickets(self) -> int:
        """Check for available tickets and send notifications.
        
        Returns:
            Number of new tickets found and notified
        """
        try:
            # Fetch data from all endpoints
            responses = await self.api_client.fetch_all_endpoints(
                self.config.api_endpoints
            )
            
            # Parse responses
            all_tickets = self.parser.parse_all_responses(responses)
            
            # Filter to only biddable tickets
            biddable_tickets = self.parser.filter_biddable(all_tickets)
            
            if not biddable_tickets:
                self.logger.info("No biddable tickets found")
                return 0
            
            # Filter out already notified tickets
            new_tickets = [
                ticket for ticket in biddable_tickets
                if not self.state_manager.is_notified(ticket.listing_id)
            ]
            
            if not new_tickets:
                self.logger.info(
                    f"Found {len(biddable_tickets)} biddable tickets, "
                    "but all have been notified already"
                )
                return 0
            
            self.logger.info(
                f"Found {len(new_tickets)} new biddable ticket(s)!"
            )
            
            # Send notification if notifier is configured
            if self.notifier:
                success = await self.notifier.send_notification(new_tickets)
                
                if success:
                    # Mark tickets as notified
                    notified_ids = {ticket.listing_id for ticket in new_tickets}
                    self.state_manager.mark_multiple_notified(notified_ids)
                    self.state_manager.save()
                    
                    return len(new_tickets)
                else:
                    self.logger.error(
                        "Failed to send Discord notification, "
                        "but continuing to monitor"
                    )
                    # Don't mark as notified so we can retry later
                    return 0
            else:
                # No notifier configured - just log the tickets
                self.logger.warning("Discord notifier not configured - logging tickets only:")
                for ticket in new_tickets:
                    self.logger.info(
                        f"  - {ticket.concert_name} | {ticket.seat_type_name} | "
                        f"{ticket.ticket_count} tickets | ¥{ticket.total_price:,} | "
                        f"{ticket.url}"
                    )
                
                # Mark as notified even without Discord to avoid repeated logs
                notified_ids = {ticket.listing_id for ticket in new_tickets}
                self.state_manager.mark_multiple_notified(notified_ids)
                self.state_manager.save()
                
                return len(new_tickets)
        
        except Exception as e:
            self.logger.error(f"Error during ticket check: {e}", exc_info=True)
            return 0
    
    async def run_once(self) -> int:
        """Run a single check cycle.
        
        Returns:
            Number of new tickets found
        """
        self.logger.info("Starting ticket check...")
        new_tickets = await self.check_tickets()
        self.logger.info(f"Ticket check completed. New tickets: {new_tickets}")
        return new_tickets
    
    async def send_heartbeat(self) -> None:
        """Send a heartbeat message to confirm the monitor is running."""
        if not self.notifier:
            return
        
        if not self.config.heartbeat_enabled:
            return
        
        try:
            now = datetime.now()
            timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
            
            # Calculate uptime if we have a last heartbeat time
            uptime_msg = ""
            if self.last_heartbeat_time:
                uptime_seconds = (now - self.last_heartbeat_time).total_seconds()
                uptime_minutes = int(uptime_seconds / 60)
                uptime_msg = f" (uptime: {uptime_minutes} min)"
            
            message = f"💚 Heartbeat: Monitor is running{uptime_msg}\n🕐 {timestamp}"
            
            await self.notifier.send_simple_message(message)
            self.last_heartbeat_time = now
            self.logger.info("Heartbeat sent")
            
        except Exception as e:
            self.logger.warning(f"Failed to send heartbeat: {e}")
    
    def should_send_heartbeat(self) -> bool:
        """Check if it's time to send a heartbeat.
        
        Returns:
            True if heartbeat should be sent
        """
        if not self.config.heartbeat_enabled:
            return False
        
        if self.last_heartbeat_time is None:
            return True
        
        elapsed = (datetime.now() - self.last_heartbeat_time).total_seconds()
        return elapsed >= self.config.heartbeat_interval
    
    async def run_forever(self) -> None:
        """Run the monitor continuously with configured interval."""
        self.running = True
        self.logger.info(
            f"Starting continuous monitoring "
            f"(interval: {self.config.polling_interval}s)"
        )
        
        if self.config.heartbeat_enabled:
            self.logger.info(
                f"Heartbeat enabled (interval: {self.config.heartbeat_interval}s)"
            )
        
        # Send startup notification if notifier is configured
        if self.notifier:
            try:
                startup_msg = "🚀 WBC Ticket Monitor started and running!"
                if self.config.heartbeat_enabled:
                    startup_msg += f"\n💚 Heartbeat: every {self.config.heartbeat_interval}s"
                await self.notifier.send_simple_message(startup_msg)
                self.last_heartbeat_time = datetime.now()
            except Exception as e:
                self.logger.warning(f"Could not send startup notification: {e}")
        
        iteration = 0
        while self.running:
            try:
                iteration += 1
                self.logger.info(f"=== Check iteration #{iteration} ===")
                
                # Check if it's time to send a heartbeat
                if self.should_send_heartbeat():
                    await self.send_heartbeat()
                
                await self.check_tickets()
                
                # Wait for next interval
                if self.running:
                    self.logger.debug(
                        f"Waiting {self.config.polling_interval} seconds "
                        "until next check..."
                    )
                    await asyncio.sleep(self.config.polling_interval)
            
            except asyncio.CancelledError:
                self.logger.info("Monitor cancelled")
                break
            except Exception as e:
                self.logger.error(
                    f"Unexpected error in monitoring loop: {e}",
                    exc_info=True
                )
                # Wait before retrying to avoid rapid error loops
                await asyncio.sleep(10)
    
    def stop(self) -> None:
        """Stop the monitor."""
        self.logger.info("Stopping monitor...")
        self.running = False


def signal_handler(monitor: TicketMonitor):
    """Handle shutdown signals.
    
    Args:
        monitor: TicketMonitor instance to stop
    """
    def handler(signum, frame):
        logger = get_logger()
        logger.info(f"Received signal {signum}, shutting down...")
        monitor.stop()
    
    return handler


async def main():
    """Main entry point."""
    # Determine config path
    config_path = sys.argv[1] if len(sys.argv) > 1 else "config.yaml"
    
    # Initialize monitor
    monitor = TicketMonitor(config_path)
    
    # Setup signal handlers for graceful shutdown
    handler = signal_handler(monitor)
    signal.signal(signal.SIGINT, handler)
    signal.signal(signal.SIGTERM, handler)
    
    # Run monitor
    try:
        await monitor.run_forever()
    except KeyboardInterrupt:
        monitor.logger.info("Keyboard interrupt received")
    finally:
        monitor.logger.info("Monitor stopped")


if __name__ == "__main__":
    asyncio.run(main())
