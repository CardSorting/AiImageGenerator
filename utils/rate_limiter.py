import time
from collections import defaultdict
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

class RateLimiter:
    """Simple rate limiter to prevent spam and manage API costs"""
    
    def __init__(self, max_uses: int = 3, window_seconds: int = 600):
        """
        Initialize rate limiter
        
        Args:
            max_uses: Maximum number of uses allowed in the time window
            window_seconds: Time window in seconds (default: 600 = 10 minutes)
        """
        self.max_uses = max_uses
        self.window_seconds = window_seconds
        self.user_usage: Dict[int, List[float]] = defaultdict(list)
        
    def _cleanup_old_entries(self, user_id: int) -> None:
        """Remove entries older than the time window"""
        current_time = time.time()
        cutoff_time = current_time - self.window_seconds
        
        self.user_usage[user_id] = [
            timestamp for timestamp in self.user_usage[user_id]
            if timestamp > cutoff_time
        ]
    
    def check_rate_limit(self, user_id: int) -> bool:
        """
        Check if user is within rate limits
        
        Args:
            user_id: Discord user ID
            
        Returns:
            True if user can make a request, False if rate limited
        """
        self._cleanup_old_entries(user_id)
        
        current_usage = len(self.user_usage[user_id])
        
        if current_usage >= self.max_uses:
            logger.info(f"User {user_id} rate limited: {current_usage}/{self.max_uses} uses")
            return False
        
        return True
    
    def record_usage(self, user_id: int) -> None:
        """
        Record a usage for the user
        
        Args:
            user_id: Discord user ID
        """
        current_time = time.time()
        self.user_usage[user_id].append(current_time)
        
        logger.info(f"Recorded usage for user {user_id}: {len(self.user_usage[user_id])}/{self.max_uses}")
    
    def get_remaining_uses(self, user_id: int) -> int:
        """
        Get remaining uses for a user
        
        Args:
            user_id: Discord user ID
            
        Returns:
            Number of remaining uses
        """
        self._cleanup_old_entries(user_id)
        current_usage = len(self.user_usage[user_id])
        return max(0, self.max_uses - current_usage)
    
    def get_cooldown_time(self, user_id: int) -> float:
        """
        Get time until rate limit resets for a user
        
        Args:
            user_id: Discord user ID
            
        Returns:
            Time in seconds until reset, 0 if not rate limited
        """
        self._cleanup_old_entries(user_id)
        
        if len(self.user_usage[user_id]) < self.max_uses:
            return 0.0
        
        # Find the oldest entry that's still within the window
        oldest_entry = min(self.user_usage[user_id])
        current_time = time.time()
        
        # Time until the oldest entry expires
        reset_time = oldest_entry + self.window_seconds - current_time
        return max(0.0, reset_time)
    
    def reset_user(self, user_id: int) -> None:
        """
        Reset rate limit for a specific user (admin function)
        
        Args:
            user_id: Discord user ID
        """
        if user_id in self.user_usage:
            del self.user_usage[user_id]
            logger.info(f"Reset rate limit for user {user_id}")
    
    def get_stats(self) -> Dict:
        """
        Get general statistics about rate limiting
        
        Returns:
            Dictionary with statistics
        """
        current_time = time.time()
        active_users = 0
        rate_limited_users = 0
        
        for user_id in list(self.user_usage.keys()):
            self._cleanup_old_entries(user_id)
            
            if self.user_usage[user_id]:
                active_users += 1
                if len(self.user_usage[user_id]) >= self.max_uses:
                    rate_limited_users += 1
        
        return {
            "active_users": active_users,
            "rate_limited_users": rate_limited_users,
            "max_uses_per_window": self.max_uses,
            "window_seconds": self.window_seconds
        }
