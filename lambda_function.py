"""AWS Lambda handler for the WBC ticket monitor."""
import asyncio
import json
import os
from pathlib import Path

# Import from src package
from src.config import Config
from src.logger import setup_logger
from src.api_client import APIClient
from src.parser import ResponseParser
from src.state_manager import StateManager
from src.notifier import DiscordNotifier, TelegramNotifier


# Initialize components outside handler for reuse across invocations
_config = None
_logger = None
_api_client = None
_parser = None
_state_manager = None
_notifier = None


def initialize_components():
    """Initialize all components (called once per container)."""
    global _config, _logger, _api_client, _parser, _state_manager, _notifier
    
    # Use /tmp for Lambda writable storage
    state_file = "/tmp/state.json"
    log_file = "/tmp/ticket_monitor.log"
    
    # Load config (can be bundled with deployment)
    config_path = os.getenv("CONFIG_PATH", "config.yaml")
    _config = Config(config_path)
    
    # Setup logger
    _logger = setup_logger(
        log_file=log_file,
        level=os.getenv("LOG_LEVEL", _config.logging_level),
        max_bytes=_config.logging_max_bytes,
        backup_count=1,  # Limited in Lambda
        console=True
    )
    
    # Initialize components
    _api_client = APIClient(
        headers=_config.headers,
        timeout=_config.http_timeout,
        max_retries=_config.http_max_retries,
        retry_backoff=_config.http_retry_backoff
    )
    
    _parser = ResponseParser()
    
    _state_manager = StateManager(
        state_file=state_file,
        cleanup_days=_config.state_cleanup_days
    )
    
    # Initialize notifier (Telegram or Discord)
    if _config.telegram_bot_token and _config.telegram_chat_id:
        _notifier = TelegramNotifier(
            bot_token=_config.telegram_bot_token,
            chat_id=_config.telegram_chat_id,
            timeout=_config.http_timeout
        )
        _logger.info("Telegram notifier enabled")
    elif _config.discord_webhook_url:
        _notifier = DiscordNotifier(
            webhook_url=_config.discord_webhook_url,
            timeout=_config.http_timeout
        )
        _logger.info("Discord notifier enabled")
    else:
        _notifier = None
        _logger.warning(
            "No notifier configured - notifications disabled. "
            "Set TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID or DISCORD_WEBHOOK_URL"
        )
    
    _logger.info("Lambda components initialized")


async def check_tickets_async():
    """Async function to check tickets."""
    try:
        # Fetch data from all endpoints
        responses = await _api_client.fetch_all_endpoints(
            _config.api_endpoints
        )
        
        # Parse responses
        all_tickets = _parser.parse_all_responses(responses)
        
        # Filter to only biddable tickets
        biddable_tickets = _parser.filter_biddable(all_tickets)
        
        if not biddable_tickets:
            _logger.info("No biddable tickets found")
            return {
                'status': 'success',
                'biddable_tickets': 0,
                'new_tickets': 0,
                'notified': False
            }
        
        # Filter out already notified tickets
        new_tickets = [
            ticket for ticket in biddable_tickets
            if not _state_manager.is_notified(ticket.listing_id)
        ]
        
        if not new_tickets:
            _logger.info(
                f"Found {len(biddable_tickets)} biddable tickets, "
                "but all have been notified already"
            )
            return {
                'status': 'success',
                'biddable_tickets': len(biddable_tickets),
                'new_tickets': 0,
                'notified': False
            }
        
        _logger.info(f"Found {len(new_tickets)} new biddable ticket(s)!")
        
        # Send notification if notifier is configured
        if _notifier:
            success = await _notifier.send_notification(new_tickets)
            
            if success:
                # Mark tickets as notified
                notified_ids = {ticket.listing_id for ticket in new_tickets}
                _state_manager.mark_multiple_notified(notified_ids)
                _state_manager.save()
                
                return {
                    'status': 'success',
                    'biddable_tickets': len(biddable_tickets),
                    'new_tickets': len(new_tickets),
                    'notified': True,
                    'ticket_ids': list(notified_ids)
                }
            else:
                _logger.error("Failed to send Discord notification")
                return {
                    'status': 'warning',
                    'message': 'Failed to send Discord notification',
                    'biddable_tickets': len(biddable_tickets),
                    'new_tickets': len(new_tickets),
                    'notified': False
                }
        else:
            # No notifier configured - just log
            _logger.warning("Discord notifier not configured - logging tickets only:")
            for ticket in new_tickets:
                _logger.info(
                    f"  - {ticket.concert_name} | {ticket.seat_type_name} | "
                    f"{ticket.ticket_count} tickets | ¥{ticket.total_price:,}"
                )
            
            # Mark as notified to avoid repeated logs
            notified_ids = {ticket.listing_id for ticket in new_tickets}
            _state_manager.mark_multiple_notified(notified_ids)
            _state_manager.save()
            
            return {
                'status': 'success',
                'biddable_tickets': len(biddable_tickets),
                'new_tickets': len(new_tickets),
                'notified': False,
                'message': 'Discord webhook not configured',
                'ticket_ids': list(notified_ids)
            }
    
    except Exception as e:
        _logger.error(f"Error during ticket check: {e}", exc_info=True)
        return {
            'status': 'error',
            'message': str(e)
        }


def lambda_handler(event, context):
    """AWS Lambda handler function.
    
    Args:
        event: Lambda event object (from EventBridge)
        context: Lambda context object
    
    Returns:
        Response dictionary with status and results
    """
    # Initialize components on first invocation
    if _config is None:
        initialize_components()
    
    _logger.info("Lambda function invoked")
    _logger.debug(f"Event: {json.dumps(event)}")
    
    # Run async ticket check
    result = asyncio.run(check_tickets_async())
    
    _logger.info(f"Lambda execution completed: {result}")
    
    return {
        'statusCode': 200,
        'body': json.dumps(result)
    }


# For local testing
if __name__ == "__main__":
    # Test the Lambda function locally
    test_event = {
        "version": "0",
        "id": "test-event",
        "detail-type": "Scheduled Event",
        "source": "aws.events"
    }
    
    class MockContext:
        function_name = "test-function"
        memory_limit_in_mb = 128
        invoked_function_arn = "arn:aws:lambda:us-east-1:123456789012:function:test"
        aws_request_id = "test-request-id"
    
    result = lambda_handler(test_event, MockContext())
    print(json.dumps(result, indent=2))
