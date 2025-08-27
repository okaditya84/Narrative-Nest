"""
API rate limiting utilities
"""
import time
import json
from typing import Dict, Optional, Tuple
from database.database import get_db


class RateLimiter:
    """Rate limiter for API calls"""
    
    def __init__(self):
        self.db = get_db()
        self.rate_limits = {
            'groq_api': {'requests_per_minute': 60, 'requests_per_hour': 1000},
            'book_generation': {'requests_per_hour': 10, 'requests_per_day': 50},
            'chapter_generation': {'requests_per_hour': 50, 'requests_per_day': 200}
        }
        self.user_requests = {}  # In-memory cache for request tracking
    
    def check_rate_limit(self, user_id: int, endpoint: str) -> Tuple[bool, str, int]:
        """
        Check if user has exceeded rate limits
        Returns: (is_allowed, message, retry_after_seconds)
        """
        if endpoint not in self.rate_limits:
            return True, "No rate limit configured", 0
        
        limits = self.rate_limits[endpoint]
        current_time = time.time()
        
        # Check minute limit
        if 'requests_per_minute' in limits:
            allowed, message, retry_after = self._check_time_window(
                user_id, endpoint, 60, limits['requests_per_minute'], current_time
            )
            if not allowed:
                return allowed, message, retry_after
        
        # Check hourly limit
        if 'requests_per_hour' in limits:
            allowed, message, retry_after = self._check_time_window(
                user_id, endpoint, 3600, limits['requests_per_hour'], current_time
            )
            if not allowed:
                return allowed, message, retry_after
        
        # Check daily limit
        if 'requests_per_day' in limits:
            allowed, message, retry_after = self._check_time_window(
                user_id, endpoint, 86400, limits['requests_per_day'], current_time
            )
            if not allowed:
                return allowed, message, retry_after
        
        return True, "Request allowed", 0
    
    def _check_time_window(self, user_id: int, endpoint: str, window_seconds: int, 
                          max_requests: int, current_time: float) -> Tuple[bool, str, int]:
        """Check rate limit for a specific time window"""
        
        # Get request history from database
        requests_in_window = self._get_requests_in_window(
            user_id, endpoint, window_seconds, current_time
        )
        
        if requests_in_window >= max_requests:
            retry_after = self._calculate_retry_after(
                user_id, endpoint, window_seconds, current_time
            )
            
            window_name = self._get_window_name(window_seconds)
            message = f"Rate limit exceeded: {max_requests} requests per {window_name}"
            
            return False, message, retry_after
        
        return True, "Request allowed", 0
    
    def _get_requests_in_window(self, user_id: int, endpoint: str, 
                               window_seconds: int, current_time: float) -> int:
        """Get number of requests in the time window"""
        
        # For minute and hour windows, use in-memory cache for performance
        if window_seconds <= 3600:
            return self._get_cached_requests(user_id, endpoint, window_seconds, current_time)
        
        # For daily window, use database
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        window_start = current_time - window_seconds
        
        cursor.execute('''
            SELECT COALESCE(SUM(request_count), 0)
            FROM api_usage 
            WHERE user_id = ? AND endpoint = ? 
            AND created_at >= datetime(?, 'unixepoch')
        ''', (user_id, endpoint, window_start))
        
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else 0
    
    def _get_cached_requests(self, user_id: int, endpoint: str, 
                           window_seconds: int, current_time: float) -> int:
        """Get requests from in-memory cache"""
        cache_key = f"{user_id}:{endpoint}"
        
        if cache_key not in self.user_requests:
            self.user_requests[cache_key] = []
        
        # Clean old requests outside the window
        window_start = current_time - window_seconds
        self.user_requests[cache_key] = [
            req_time for req_time in self.user_requests[cache_key] 
            if req_time >= window_start
        ]
        
        return len(self.user_requests[cache_key])
    
    def _calculate_retry_after(self, user_id: int, endpoint: str, 
                             window_seconds: int, current_time: float) -> int:
        """Calculate retry after seconds"""
        if window_seconds <= 3600:
            # For cached requests, find the oldest request in window
            cache_key = f"{user_id}:{endpoint}"
            if cache_key in self.user_requests and self.user_requests[cache_key]:
                oldest_request = min(self.user_requests[cache_key])
                retry_after = oldest_request + window_seconds - current_time
                return max(1, int(retry_after))
        
        # Default retry after time
        return min(window_seconds // 10, 300)  # Max 5 minutes
    
    def _get_window_name(self, window_seconds: int) -> str:
        """Get human-readable window name"""
        if window_seconds == 60:
            return "minute"
        elif window_seconds == 3600:
            return "hour"
        elif window_seconds == 86400:
            return "day"
        else:
            return f"{window_seconds} seconds"
    
    def record_request(self, user_id: int, endpoint: str):
        """Record a request for rate limiting"""
        current_time = time.time()
        
        # Add to in-memory cache
        cache_key = f"{user_id}:{endpoint}"
        if cache_key not in self.user_requests:
            self.user_requests[cache_key] = []
        
        self.user_requests[cache_key].append(current_time)
        
        # Record in database for persistent tracking
        self._record_in_database(user_id, endpoint)
    
    def _record_in_database(self, user_id: int, endpoint: str):
        """Record request in database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Try to update existing record for today
        cursor.execute('''
            UPDATE api_usage 
            SET request_count = request_count + 1 
            WHERE user_id = ? AND endpoint = ? AND date = DATE('now')
        ''', (user_id, endpoint))
        
        # If no existing record, create new one
        if cursor.rowcount == 0:
            cursor.execute('''
                INSERT INTO api_usage (user_id, endpoint, request_count, date)
                VALUES (?, ?, 1, DATE('now'))
            ''', (user_id, endpoint))
        
        conn.commit()
        conn.close()
    
    def get_user_usage_stats(self, user_id: int) -> Dict:
        """Get usage statistics for a user"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get today's usage
        cursor.execute('''
            SELECT endpoint, request_count
            FROM api_usage 
            WHERE user_id = ? AND date = DATE('now')
        ''', (user_id,))
        
        today_usage = {row[0]: row[1] for row in cursor.fetchall()}
        
        # Get this week's usage
        cursor.execute('''
            SELECT endpoint, SUM(request_count) as total
            FROM api_usage 
            WHERE user_id = ? AND date >= DATE('now', '-7 days')
            GROUP BY endpoint
        ''', (user_id,))
        
        week_usage = {row[0]: row[1] for row in cursor.fetchall()}
        
        # Get this month's usage
        cursor.execute('''
            SELECT endpoint, SUM(request_count) as total
            FROM api_usage 
            WHERE user_id = ? AND date >= DATE('now', 'start of month')
            GROUP BY endpoint
        ''', (user_id,))
        
        month_usage = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        
        return {
            'today': today_usage,
            'week': week_usage,
            'month': month_usage,
            'limits': self.rate_limits
        }
    
    def cleanup_old_records(self, days_to_keep: int = 30):
        """Clean up old usage records"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM api_usage 
            WHERE date < DATE('now', '-{} days')
        '''.format(days_to_keep))
        
        deleted_count = cursor.rowcount
        conn.commit()
        conn.close()
        
        return deleted_count
    
    def update_rate_limits(self, endpoint: str, limits: Dict):
        """Update rate limits for an endpoint"""
        if endpoint in self.rate_limits:
            self.rate_limits[endpoint].update(limits)
        else:
            self.rate_limits[endpoint] = limits
    
    def is_request_allowed(self, user_id: int, endpoint: str) -> bool:
        """Simple check if request is allowed"""
        allowed, _, _ = self.check_rate_limit(user_id, endpoint)
        return allowed


class BatchProcessor:
    """Process requests in batches to respect rate limits"""
    
    def __init__(self, rate_limiter: RateLimiter):
        self.rate_limiter = rate_limiter
        self.batch_size = 5
        self.batch_delay = 2.0  # seconds between batches
    
    def process_batch(self, user_id: int, endpoint: str, items: list, 
                     process_func, batch_size: Optional[int] = None):
        """Process items in batches with rate limiting"""
        if batch_size is None:
            batch_size = self.batch_size
        
        results = []
        errors = []
        
        for i in range(0, len(items), batch_size):
            batch = items[i:i + batch_size]
            
            for item in batch:
                # Check rate limit before processing
                allowed, message, retry_after = self.rate_limiter.check_rate_limit(user_id, endpoint)
                
                if not allowed:
                    if retry_after > 0:
                        time.sleep(retry_after)
                    else:
                        errors.append(f"Rate limit exceeded: {message}")
                        continue
                
                try:
                    # Process the item
                    result = process_func(item)
                    results.append(result)
                    
                    # Record the request
                    self.rate_limiter.record_request(user_id, endpoint)
                    
                except Exception as e:
                    errors.append(f"Error processing item {item}: {str(e)}")
            
            # Delay between batches (except for the last batch)
            if i + batch_size < len(items):
                time.sleep(self.batch_delay)
        
        return results, errors


# Global rate limiter instance
rate_limiter = None


def get_rate_limiter():
    """Get rate limiter instance"""
    global rate_limiter
    if rate_limiter is None:
        rate_limiter = RateLimiter()
    return rate_limiter


def get_batch_processor():
    """Get batch processor instance"""
    return BatchProcessor(get_rate_limiter())
