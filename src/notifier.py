"""Notifier for ticket availability (Discord and Telegram support)."""
import aiohttp
from typing import List, Dict, Any, Optional
from datetime import datetime

from .parser import TicketInfo
from .logger import get_logger


class TelegramNotifier:
    """Send notifications via Telegram Bot API."""
    
    def __init__(self, bot_token: str, chat_id: str, timeout: int = 30):
        """Initialize Telegram notifier.
        
        Args:
            bot_token: Telegram bot token from @BotFather
            chat_id: Telegram chat ID to send messages to
            timeout: Request timeout in seconds
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.logger = get_logger()
    
    def format_ticket_message(self, tickets: List[TicketInfo]) -> str:
        """Format tickets into a Telegram message.
        
        Args:
            tickets: List of TicketInfo objects
        
        Returns:
            Formatted message string
        """
        # Group tickets by concert/game
        tickets_by_game: Dict[str, List[TicketInfo]] = {}
        for ticket in tickets:
            game_key = f"{ticket.concert_name} ({ticket.concert_date})"
            if game_key not in tickets_by_game:
                tickets_by_game[game_key] = []
            tickets_by_game[game_key].append(ticket)
        
        # Build message
        message_parts = [
            "🎉 *Available Tickets Found!*",
            f"Found {len(tickets)} available ticket listing(s)\n"
        ]
        
        for game_key, game_tickets in tickets_by_game.items():
            message_parts.append(f"🎫 *{game_key}*")
            message_parts.append(f"Venue: {game_tickets[0].venue_name}\n")
            
            for ticket in game_tickets:
                price_formatted = f"¥{ticket.total_price:,}"
                message_parts.append(
                    f"• *{ticket.seat_type_name}*\n"
                    f"  {ticket.ticket_count} tickets - {price_formatted}\n"
                    f"  [View Listing]({ticket.url})"
                )
            message_parts.append("")  # Empty line between games
        
        return "\n".join(message_parts)
    
    async def send_notification(self, tickets: List[TicketInfo]) -> bool:
        """Send notification for available tickets.
        
        Args:
            tickets: List of TicketInfo objects to notify about
        
        Returns:
            True if notification sent successfully, False otherwise
        """
        if not tickets:
            self.logger.debug("No tickets to notify about")
            return True
        
        try:
            message = self.format_ticket_message(tickets)
            
            payload = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "Markdown",
                "disable_web_page_preview": True
            }
            
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.post(self.api_url, json=payload) as response:
                    if response.status == 200:
                        self.logger.info(
                            f"Successfully sent Telegram notification for "
                            f"{len(tickets)} ticket(s)"
                        )
                        return True
                    else:
                        error_text = await response.text()
                        self.logger.error(
                            f"Telegram API returned status {response.status}: "
                            f"{error_text}"
                        )
                        return False
        
        except aiohttp.ClientError as e:
            self.logger.error(f"Error sending Telegram notification: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error sending notification: {e}")
            return False
    
    async def send_simple_message(self, message: str) -> bool:
        """Send a simple text message to Telegram.
        
        Args:
            message: Text message to send
        
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            payload = {
                "chat_id": self.chat_id,
                "text": message
            }
            
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.post(self.api_url, json=payload) as response:
                    return response.status == 200
        
        except Exception as e:
            self.logger.error(f"Error sending simple message: {e}")
            return False


class DiscordNotifier:
    """Send notifications via Discord webhook."""
    
    def __init__(self, webhook_url: str, timeout: int = 30):
        """Initialize Discord notifier.
        
        Args:
            webhook_url: Discord webhook URL
            timeout: Request timeout in seconds
        """
        self.webhook_url = webhook_url
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.logger = get_logger()
    
    def format_ticket_message(self, ticket: TicketInfo) -> str:
        """Format a single ticket into a message section.
        
        Args:
            ticket: TicketInfo object
        
        Returns:
            Formatted message string
        """
        # Format price with thousands separator
        price_formatted = f"¥{ticket.total_price:,}"
        
        message = (
            f"**Game:** {ticket.concert_name}\n"
            f"**Date:** {ticket.concert_date}\n"
            f"**Venue:** {ticket.venue_name}\n"
            f"**Seat Type:** {ticket.seat_type_name}\n"
            f"**Tickets:** {ticket.ticket_count} available\n"
            f"**Price:** {price_formatted}\n"
            f"**Link:** {ticket.url}\n"
        )
        
        return message
    
    def create_embed(self, tickets: List[TicketInfo]) -> Dict[str, Any]:
        """Create Discord embed for ticket notifications.
        
        Args:
            tickets: List of TicketInfo objects
        
        Returns:
            Discord embed dictionary
        """
        # Group tickets by concert/game
        tickets_by_game: Dict[str, List[TicketInfo]] = {}
        for ticket in tickets:
            game_key = f"{ticket.concert_name} ({ticket.concert_date})"
            if game_key not in tickets_by_game:
                tickets_by_game[game_key] = []
            tickets_by_game[game_key].append(ticket)
        
        # Create embed fields
        fields = []
        for game_key, game_tickets in tickets_by_game.items():
            # Create a field for each game with multiple tickets
            ticket_details = []
            for ticket in game_tickets:
                price_formatted = f"¥{ticket.total_price:,}"
                detail = (
                    f"• **{ticket.seat_type_name}**\n"
                    f"  {ticket.ticket_count} tickets - {price_formatted}\n"
                    f"  [View Listing]({ticket.url})"
                )
                ticket_details.append(detail)
            
            fields.append({
                "name": f"🎫 {game_key}",
                "value": "\n".join(ticket_details),
                "inline": False
            })
        
        embed = {
            "title": "🎉 Available Tickets Found!",
            "description": f"Found {len(tickets)} available ticket listing(s)",
            "color": 0x00FF00,  # Green color
            "fields": fields,
            "footer": {
                "text": "WBC 2026 Ticket Monitor"
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return embed
    
    async def send_notification(self, tickets: List[TicketInfo]) -> bool:
        """Send notification for available tickets.
        
        Args:
            tickets: List of TicketInfo objects to notify about
        
        Returns:
            True if notification sent successfully, False otherwise
        """
        if not tickets:
            self.logger.debug("No tickets to notify about")
            return True
        
        try:
            embed = self.create_embed(tickets)
            
            payload = {
                "embeds": [embed],
                "username": "WBC Ticket Monitor"
            }
            
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.post(
                    self.webhook_url,
                    json=payload
                ) as response:
                    if response.status == 204:
                        self.logger.info(
                            f"Successfully sent Discord notification for "
                            f"{len(tickets)} ticket(s)"
                        )
                        return True
                    else:
                        error_text = await response.text()
                        self.logger.error(
                            f"Discord webhook returned status {response.status}: "
                            f"{error_text}"
                        )
                        return False
        
        except aiohttp.ClientError as e:
            self.logger.error(f"Error sending Discord notification: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error sending notification: {e}")
            return False
    
    async def send_simple_message(self, message: str) -> bool:
        """Send a simple text message to Discord.
        
        Args:
            message: Text message to send
        
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            payload = {
                "content": message,
                "username": "WBC Ticket Monitor"
            }
            
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.post(
                    self.webhook_url,
                    json=payload
                ) as response:
                    return response.status == 204
        
        except Exception as e:
            self.logger.error(f"Error sending simple message: {e}")
            return False
