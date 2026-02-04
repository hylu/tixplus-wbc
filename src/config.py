"""Configuration management for the ticket monitor."""
import os
import yaml
from pathlib import Path
from typing import Dict, List, Any


class Config:
    """Configuration manager for loading and accessing settings."""
    
    def __init__(self, config_path: str = "config.yaml"):
        """Initialize configuration from YAML file.
        
        Args:
            config_path: Path to the configuration file
        """
        self.config_path = Path(config_path)
        self._config: Dict[str, Any] = {}
        self.load()
    
    def load(self) -> None:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)
    
    @property
    def api_endpoints(self) -> List[Dict[str, Any]]:
        """Get list of API endpoints to monitor."""
        return self._config.get('api_endpoints', [])
    
    @property
    def discord_webhook_url(self) -> str:
        """Get Discord webhook URL from config or environment variable."""
        # Environment variable takes precedence
        env_webhook = os.getenv('DISCORD_WEBHOOK_URL')
        if env_webhook:
            return env_webhook
        return self._config.get('discord_webhook_url', '')
    
    @property
    def telegram_bot_token(self) -> str:
        """Get Telegram bot token from config or environment variable."""
        # Environment variable takes precedence
        env_token = os.getenv('TELEGRAM_BOT_TOKEN')
        if env_token:
            return env_token
        return self._config.get('telegram_bot_token', '')
    
    @property
    def telegram_chat_id(self) -> str:
        """Get Telegram chat ID from config or environment variable."""
        # Environment variable takes precedence
        env_chat_id = os.getenv('TELEGRAM_CHAT_ID')
        if env_chat_id:
            return env_chat_id
        return self._config.get('telegram_chat_id', '')
    
    @property
    def polling_interval(self) -> int:
        """Get polling interval in seconds."""
        return self._config.get('polling_interval', 60)
    
    @property
    def http_timeout(self) -> int:
        """Get HTTP request timeout."""
        return self._config.get('http', {}).get('timeout', 30)
    
    @property
    def http_max_retries(self) -> int:
        """Get maximum number of HTTP retries."""
        return self._config.get('http', {}).get('max_retries', 3)
    
    @property
    def http_retry_backoff(self) -> float:
        """Get HTTP retry backoff multiplier."""
        return self._config.get('http', {}).get('retry_backoff', 2.0)
    
    @property
    def headers(self) -> Dict[str, str]:
        """Get HTTP headers for API requests."""
        return self._config.get('headers', {})
    
    @property
    def logging_level(self) -> str:
        """Get logging level."""
        return self._config.get('logging', {}).get('level', 'INFO')
    
    @property
    def logging_file(self) -> str:
        """Get logging file path."""
        return self._config.get('logging', {}).get('file', 'logs/ticket_monitor.log')
    
    @property
    def logging_max_bytes(self) -> int:
        """Get maximum log file size in bytes."""
        return self._config.get('logging', {}).get('max_bytes', 10485760)
    
    @property
    def logging_backup_count(self) -> int:
        """Get number of log file backups to keep."""
        return self._config.get('logging', {}).get('backup_count', 5)
    
    @property
    def state_file(self) -> str:
        """Get state file path."""
        return self._config.get('state', {}).get('file', 'state.json')
    
    @property
    def state_cleanup_days(self) -> int:
        """Get number of days to keep state entries."""
        return self._config.get('state', {}).get('cleanup_days', 7)
    
    @property
    def heartbeat_enabled(self) -> bool:
        """Get whether heartbeat is enabled."""
        return self._config.get('heartbeat', {}).get('enabled', True)
    
    @property
    def heartbeat_interval(self) -> int:
        """Get heartbeat interval in seconds."""
        return self._config.get('heartbeat', {}).get('interval', 1800)
    
    @property
    def rate_limiting_enabled(self) -> bool:
        """Get whether rate limiting is enabled."""
        return self._config.get('rate_limiting', {}).get('enabled', True)
    
    @property
    def rate_limiting_delay(self) -> float:
        """Get delay between requests in seconds."""
        return self._config.get('rate_limiting', {}).get('delay_between_requests', 1.0)
    
    @property
    def rate_limiting_randomize(self) -> bool:
        """Get whether to randomize delays."""
        return self._config.get('rate_limiting', {}).get('randomize_delay', True)
    
    @property
    def rate_limiting_max_per_minute(self) -> int:
        """Get maximum requests per minute."""
        return self._config.get('rate_limiting', {}).get('max_requests_per_minute', 30)
    
    def validate(self) -> None:
        """Validate required configuration settings.
        
        Raises:
            ValueError: If required settings are missing or invalid
        """
        if not self.api_endpoints:
            raise ValueError("No API endpoints configured")
        
        if self.polling_interval < 1:
            raise ValueError("Polling interval must be at least 1 second")
