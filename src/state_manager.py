"""State management for tracking notified listings."""
import json
from pathlib import Path
from typing import Set, Dict, Any
from datetime import datetime, timedelta

from .logger import get_logger


class StateManager:
    """Manages state to prevent duplicate notifications."""
    
    def __init__(self, state_file: str = "state.json", cleanup_days: int = 7):
        """Initialize state manager.
        
        Args:
            state_file: Path to state file
            cleanup_days: Number of days to keep state entries
        """
        self.state_file = Path(state_file)
        self.cleanup_days = cleanup_days
        self.logger = get_logger()
        self._notified_listings: Dict[int, str] = {}
        self.load()
    
    def load(self) -> None:
        """Load state from file."""
        if not self.state_file.exists():
            self.logger.info("State file not found, starting with empty state")
            self._notified_listings = {}
            return
        
        try:
            with open(self.state_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self._notified_listings = {
                    int(k): v for k, v in data.get('notified_listings', {}).items()
                }
            
            self.logger.info(
                f"Loaded state with {len(self._notified_listings)} tracked listings"
            )
            
            # Clean up old entries
            self._cleanup_old_entries()
            
        except Exception as e:
            self.logger.error(f"Error loading state file: {e}")
            self._notified_listings = {}
    
    def save(self) -> None:
        """Save state to file."""
        try:
            # Ensure parent directory exists
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                'notified_listings': {
                    str(k): v for k, v in self._notified_listings.items()
                },
                'last_updated': datetime.now().isoformat()
            }
            
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.debug(f"Saved state with {len(self._notified_listings)} listings")
            
        except Exception as e:
            self.logger.error(f"Error saving state file: {e}")
    
    def is_notified(self, listing_id: int) -> bool:
        """Check if a listing has already been notified.
        
        Args:
            listing_id: Listing ID to check
        
        Returns:
            True if already notified, False otherwise
        """
        return listing_id in self._notified_listings
    
    def mark_notified(self, listing_id: int) -> None:
        """Mark a listing as notified.
        
        Args:
            listing_id: Listing ID to mark
        """
        self._notified_listings[listing_id] = datetime.now().isoformat()
        self.logger.debug(f"Marked listing {listing_id} as notified")
    
    def mark_multiple_notified(self, listing_ids: Set[int]) -> None:
        """Mark multiple listings as notified.
        
        Args:
            listing_ids: Set of listing IDs to mark
        """
        timestamp = datetime.now().isoformat()
        for listing_id in listing_ids:
            self._notified_listings[listing_id] = timestamp
        
        if listing_ids:
            self.logger.info(f"Marked {len(listing_ids)} listings as notified")
    
    def _cleanup_old_entries(self) -> None:
        """Remove entries older than cleanup_days."""
        if not self._notified_listings:
            return
        
        cutoff_date = datetime.now() - timedelta(days=self.cleanup_days)
        original_count = len(self._notified_listings)
        
        # Filter out old entries
        self._notified_listings = {
            listing_id: timestamp
            for listing_id, timestamp in self._notified_listings.items()
            if datetime.fromisoformat(timestamp) > cutoff_date
        }
        
        removed_count = original_count - len(self._notified_listings)
        if removed_count > 0:
            self.logger.info(
                f"Cleaned up {removed_count} old entries "
                f"(older than {self.cleanup_days} days)"
            )
    
    def get_stats(self) -> Dict[str, Any]:
        """Get state statistics.
        
        Returns:
            Dictionary with state statistics
        """
        return {
            'total_notified': len(self._notified_listings),
            'oldest_entry': min(self._notified_listings.values()) if self._notified_listings else None,
            'newest_entry': max(self._notified_listings.values()) if self._notified_listings else None
        }
