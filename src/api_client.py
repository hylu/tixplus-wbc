"""API client for fetching ticket data from TixPlus."""
import asyncio
import aiohttp
import random
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)

from .logger import get_logger


class APIClient:
    """Async HTTP client for fetching ticket listings."""
    
    def __init__(
        self,
        headers: Dict[str, str],
        timeout: int = 30,
        max_retries: int = 3,
        retry_backoff: float = 2.0,
        error_callback: Optional[Callable[[int, str], None]] = None,
        rate_limit_enabled: bool = True,
        rate_limit_delay: float = 1.0,
        rate_limit_randomize: bool = True,
        rate_limit_max_per_minute: int = 30
    ):
        """Initialize API client.
        
        Args:
            headers: HTTP headers to include in requests
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
            retry_backoff: Exponential backoff multiplier for retries
            error_callback: Optional callback function for HTTP errors (status_code, message)
            rate_limit_enabled: Whether to enable rate limiting
            rate_limit_delay: Delay between requests in seconds
            rate_limit_randomize: Whether to add random jitter to delays
            rate_limit_max_per_minute: Maximum requests per minute
        """
        self.headers = headers
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.max_retries = max_retries
        self.retry_backoff = retry_backoff
        self.error_callback = error_callback
        self.logger = get_logger()
        self._last_409_notification = None  # Track last 409 notification time
        self._last_403_notification = None  # Track last 403 notification time
        
        # Rate limiting settings
        self.rate_limit_enabled = rate_limit_enabled
        self.rate_limit_delay = rate_limit_delay
        self.rate_limit_randomize = rate_limit_randomize
        self.rate_limit_max_per_minute = rate_limit_max_per_minute
        
        # Rate limiting state
        self._last_request_time: Optional[datetime] = None
        self._request_count = 0
        self._request_window_start: Optional[datetime] = None
    
    async def fetch_endpoint(
        self,
        url: str,
        concert_id: int,
        name: str
    ) -> Optional[Dict[str, Any]]:
        """Fetch data from a single endpoint with retry logic.
        
        Args:
            url: API endpoint URL
            concert_id: Concert ID for this endpoint
            name: Human-readable name for this endpoint
        
        Returns:
            Dictionary containing response data and metadata, or None on failure
        """
        @retry(
            stop=stop_after_attempt(self.max_retries),
            wait=wait_exponential(multiplier=self.retry_backoff, min=1, max=10),
            retry=retry_if_exception_type((aiohttp.ClientError, asyncio.TimeoutError)),
            reraise=True
        )
        async def _fetch_with_retry():
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.get(url, headers=self.headers) as response:
                    # Log response data at debug level if status is not successful
                    if response.status >= 400:
                        response_text = await response.text()
                        self.logger.debug(
                            f"Error response for {name} (status {response.status}): {response_text}"
                        )
                    response.raise_for_status()
                    return await response.json()
        
        try:
            self.logger.debug(f"Fetching {name} (ID: {concert_id}) from {url}")
            data = await _fetch_with_retry()
            
            return {
                'url': url,
                'concert_id': concert_id,
                'name': name,
                'data': data,
                'success': True
            }
            
        except aiohttp.ClientError as e:
            self.logger.error(f"HTTP error fetching {name}: {e}")
            
            # Detect status code
            status_code = None
            if hasattr(e, 'status'):
                status_code = e.status
            else:
                # Try to extract from error message
                error_str = str(e)
                if '403' in error_str:
                    status_code = 403
                elif '409' in error_str:
                    status_code = 409
            
            # Try to get response data for debugging
            try:
                if hasattr(e, 'response') and e.response is not None:
                    response_text = await e.response.text()
                    self.logger.debug(f"Response data for {name}: {response_text}")
            except Exception:
                pass
            
            # Handle specific error codes
            if status_code == 403:
                self.logger.warning(
                    f"Rate limit detected (403 Forbidden) for {name}. "
                    "Consider increasing polling_interval or rate_limiting.delay_between_requests"
                )
                if self.error_callback:
                    self.error_callback(403, f"Rate limit detected for {name}")
            elif status_code == 409:
                if self.error_callback:
                    self.error_callback(409, f"Authentication failed for {name}")
            
            return {
                'url': url,
                'concert_id': concert_id,
                'name': name,
                'data': None,
                'success': False,
                'error': str(e),
                'status_code': status_code
            }
        except asyncio.TimeoutError:
            self.logger.error(f"Timeout fetching {name}")
            return {
                'url': url,
                'concert_id': concert_id,
                'name': name,
                'data': None,
                'success': False,
                'error': 'Timeout'
            }
        except Exception as e:
            self.logger.error(f"Unexpected error fetching {name}: {e}")
            return {
                'url': url,
                'concert_id': concert_id,
                'name': name,
                'data': None,
                'success': False,
                'error': str(e)
            }
    
    def should_notify_409(self) -> bool:
        """Check if we should send a 409 notification.
        
        Throttles notifications to avoid spam (max once per hour).
        
        Returns:
            True if notification should be sent
        """
        if self._last_409_notification is None:
            return True
        
        # Only notify once per hour
        elapsed = datetime.now() - self._last_409_notification
        return elapsed > timedelta(hours=1)
    
    def mark_409_notified(self) -> None:
        """Mark that a 409 notification was sent."""
        self._last_409_notification = datetime.now()
    
    def should_notify_403(self) -> bool:
        """Check if we should send a 403 notification.
        
        Throttles notifications to avoid spam (max once per hour).
        
        Returns:
            True if notification should be sent
        """
        if self._last_403_notification is None:
            return True
        
        # Only notify once per hour
        elapsed = datetime.now() - self._last_403_notification
        return elapsed > timedelta(hours=1)
    
    def mark_403_notified(self) -> None:
        """Mark that a 403 notification was sent."""
        self._last_403_notification = datetime.now()
    
    async def _throttle_request(self) -> None:
        """Throttle requests to avoid rate limiting.
        
        Implements:
        - Delay between requests
        - Random jitter if enabled
        - Per-minute request limit
        """
        if not self.rate_limit_enabled:
            return
        
        now = datetime.now()
        
        # Check per-minute limit
        if self._request_window_start is None:
            self._request_window_start = now
            self._request_count = 0
        else:
            window_elapsed = (now - self._request_window_start).total_seconds()
            if window_elapsed >= 60:
                # Reset window
                self._request_window_start = now
                self._request_count = 0
            elif self._request_count >= self.rate_limit_max_per_minute:
                # Wait until window resets
                wait_time = 60 - window_elapsed
                self.logger.warning(
                    f"Rate limit reached ({self._request_count} requests/min). "
                    f"Waiting {wait_time:.1f}s..."
                )
                await asyncio.sleep(wait_time)
                self._request_window_start = datetime.now()
                self._request_count = 0
        
        # Apply delay between requests
        if self._last_request_time is not None:
            elapsed = (now - self._last_request_time).total_seconds()
            delay = self.rate_limit_delay
            
            # Add random jitter (±50%)
            if self.rate_limit_randomize:
                jitter = delay * 0.5
                delay = delay + random.uniform(-jitter, jitter)
                delay = max(0.1, delay)  # Ensure minimum delay
            
            if elapsed < delay:
                wait_time = delay - elapsed
                self.logger.debug(f"Throttling: waiting {wait_time:.2f}s before next request")
                await asyncio.sleep(wait_time)
        
        self._last_request_time = datetime.now()
        self._request_count += 1
    
    async def fetch_all_endpoints(
        self,
        endpoints: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Fetch data from all endpoints with rate limiting.
        
        If rate limiting is enabled, fetches endpoints sequentially with delays.
        Otherwise, fetches concurrently for maximum speed.
        
        Args:
            endpoints: List of endpoint configurations with 'url', 'concert_id', 'name'
        
        Returns:
            List of results from all endpoints
        """
        self.logger.info(f"Fetching data from {len(endpoints)} endpoints...")
        
        if self.rate_limit_enabled:
            # Sequential execution with throttling
            results = []
            consecutive_403_count = 0
            
            for i, endpoint in enumerate(endpoints):
                # Apply throttling before each request
                await self._throttle_request()
                
                self.logger.debug(
                    f"Fetching endpoint {i+1}/{len(endpoints)}: {endpoint['name']}"
                )
                
                result = await self.fetch_endpoint(
                    endpoint['url'],
                    endpoint['concert_id'],
                    endpoint['name']
                )
                results.append(result)
                
                # Check for 403 errors and apply exponential backoff
                if result and result.get('status_code') == 403:
                    consecutive_403_count += 1
                    backoff_time = min(2 ** consecutive_403_count, 60)  # Max 60 seconds
                    self.logger.warning(
                        f"403 error detected ({consecutive_403_count} consecutive). "
                        f"Applying exponential backoff: {backoff_time}s"
                    )
                    await asyncio.sleep(backoff_time)
                else:
                    # Reset counter on successful request
                    if result and result.get('success'):
                        consecutive_403_count = 0
        else:
            # Concurrent execution (original behavior)
            self.logger.debug("Rate limiting disabled - fetching concurrently")
            tasks = [
                self.fetch_endpoint(
                    endpoint['url'],
                    endpoint['concert_id'],
                    endpoint['name']
                )
                for endpoint in endpoints
            ]
            results = await asyncio.gather(*tasks, return_exceptions=False)
        
        successful = sum(1 for r in results if r and r.get('success'))
        self.logger.info(f"Successfully fetched {successful}/{len(endpoints)} endpoints")
        
        return results
