"""
Utility helper functions
"""
import os
import re
import uuid
import hashlib
import json
import mimetypes
from typing import Dict, List, Optional, Any, Union, Tuple
from datetime import datetime, timedelta
from pathlib import Path


def generate_unique_id(prefix: str = "") -> str:
    """Generate a unique ID"""
    unique_id = str(uuid.uuid4()).replace('-', '')
    return f"{prefix}{unique_id}" if prefix else unique_id


def hash_string(text: str, algorithm: str = 'sha256') -> str:
    """Hash a string using specified algorithm"""
    if algorithm == 'md5':
        return hashlib.md5(text.encode()).hexdigest()
    elif algorithm == 'sha1':
        return hashlib.sha1(text.encode()).hexdigest()
    elif algorithm == 'sha256':
        return hashlib.sha256(text.encode()).hexdigest()
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")


def sanitize_text(text: str, max_length: Optional[int] = None) -> str:
    """Sanitize text for safe display"""
    if not text:
        return ""
    
    # Remove or replace potentially harmful characters
    text = re.sub(r'[<>]', '', text)  # Remove angle brackets
    text = re.sub(r'[^\w\s\-.,!?:;"\'()@#$%&+=]', '', text)  # Keep only safe characters
    
    # Normalize whitespace
    text = ' '.join(text.split())
    
    # Truncate if needed
    if max_length and len(text) > max_length:
        text = text[:max_length - 3] + "..."
    
    return text


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    import math
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    
    return f"{s} {size_names[i]}"


def format_datetime(dt: Union[datetime, str], format_type: str = "readable") -> str:
    """Format datetime for display"""
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        except ValueError:
            return dt  # Return original string if parsing fails
    
    if not isinstance(dt, datetime):
        return str(dt)
    
    if format_type == "readable":
        return dt.strftime("%B %d, %Y at %I:%M %p")
    elif format_type == "short":
        return dt.strftime("%m/%d/%Y")
    elif format_type == "time":
        return dt.strftime("%I:%M %p")
    elif format_type == "iso":
        return dt.isoformat()
    else:
        return dt.strftime(format_type)


def calculate_reading_time(word_count: int, words_per_minute: int = 200) -> str:
    """Calculate estimated reading time"""
    if word_count <= 0:
        return "0 minutes"
    
    minutes = max(1, round(word_count / words_per_minute))
    
    if minutes < 60:
        return f"{minutes} minute{'s' if minutes != 1 else ''}"
    else:
        hours = minutes // 60
        remaining_minutes = minutes % 60
        
        time_str = f"{hours} hour{'s' if hours != 1 else ''}"
        if remaining_minutes > 0:
            time_str += f" {remaining_minutes} minute{'s' if remaining_minutes != 1 else ''}"
        
        return time_str


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text with suffix"""
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def extract_keywords(text: str, max_keywords: int = 10) -> List[str]:
    """Extract keywords from text (simple implementation)"""
    if not text:
        return []
    
    # Convert to lowercase and remove punctuation
    text = re.sub(r'[^\w\s]', ' ', text.lower())
    words = text.split()
    
    # Remove common stop words
    stop_words = {
        'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
        'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
        'to', 'was', 'will', 'with', 'would', 'you', 'your', 'this', 'they',
        'have', 'had', 'what', 'when', 'where', 'who', 'which', 'why', 'how'
    }
    
    # Filter words and count frequency
    word_freq = {}
    for word in words:
        if len(word) > 3 and word not in stop_words:
            word_freq[word] = word_freq.get(word, 0) + 1
    
    # Sort by frequency and return top keywords
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    return [word for word, freq in sorted_words[:max_keywords]]


def create_directory_if_not_exists(directory_path: str) -> bool:
    """Create directory if it doesn't exist"""
    try:
        Path(directory_path).mkdir(parents=True, exist_ok=True)
        return True
    except Exception:
        return False


def safe_json_loads(json_str: str, default: Any = None) -> Any:
    """Safely load JSON string"""
    try:
        return json.loads(json_str) if json_str else default
    except (json.JSONDecodeError, TypeError):
        return default


def safe_json_dumps(obj: Any, default: str = "{}") -> str:
    """Safely dump object to JSON string"""
    try:
        return json.dumps(obj, default=str)
    except (TypeError, ValueError):
        return default


def get_file_extension(filename: str) -> str:
    """Get file extension from filename"""
    return Path(filename).suffix.lower()


def get_mime_type(filename: str) -> str:
    """Get MIME type for filename"""
    mime_type, _ = mimetypes.guess_type(filename)
    return mime_type or 'application/octet-stream'


def is_safe_filename(filename: str) -> bool:
    """Check if filename is safe"""
    # Check for dangerous patterns
    dangerous_patterns = [
        '..',  # Directory traversal
        '/',   # Path separator
        '\\',  # Windows path separator
        ':',   # Drive letter (Windows)
        '*',   # Wildcard
        '?',   # Wildcard
        '"',   # Quote
        '<',   # Redirect
        '>',   # Redirect
        '|',   # Pipe
    ]
    
    return not any(pattern in filename for pattern in dangerous_patterns)


def generate_slug(text: str, max_length: int = 50) -> str:
    """Generate URL-friendly slug from text"""
    # Convert to lowercase
    slug = text.lower()
    
    # Replace spaces and special characters with hyphens
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[\s_-]+', '-', slug)
    
    # Remove leading/trailing hyphens
    slug = slug.strip('-')
    
    # Truncate if too long
    if len(slug) > max_length:
        slug = slug[:max_length].rstrip('-')
    
    return slug or 'untitled'


def paginate_list(items: List[Any], page: int = 1, per_page: int = 10) -> Dict:
    """Paginate a list of items"""
    total_items = len(items)
    total_pages = (total_items + per_page - 1) // per_page
    
    # Ensure page is within valid range
    page = max(1, min(page, total_pages))
    
    start_index = (page - 1) * per_page
    end_index = start_index + per_page
    
    return {
        'items': items[start_index:end_index],
        'page': page,
        'per_page': per_page,
        'total_items': total_items,
        'total_pages': total_pages,
        'has_prev': page > 1,
        'has_next': page < total_pages,
        'prev_page': page - 1 if page > 1 else None,
        'next_page': page + 1 if page < total_pages else None
    }


def merge_dicts(dict1: Dict, dict2: Dict, deep: bool = True) -> Dict:
    """Merge two dictionaries"""
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and deep and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value, deep)
        else:
            result[key] = value
    
    return result


def format_currency(amount: float, currency: str = "USD") -> str:
    """Format currency amount"""
    if currency == "USD":
        return f"${amount:.2f}"
    else:
        return f"{amount:.2f} {currency}"


def calculate_percentage(part: float, total: float) -> float:
    """Calculate percentage"""
    if total == 0:
        return 0.0
    return round((part / total) * 100, 2)


def time_ago(dt: Union[datetime, str]) -> str:
    """Get human-readable time ago string"""
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        except ValueError:
            return "unknown time"
    
    if not isinstance(dt, datetime):
        return "unknown time"
    
    now = datetime.now()
    if dt.tzinfo is not None and now.tzinfo is None:
        # Handle timezone-aware datetime
        import pytz
        now = pytz.UTC.localize(now)
    
    diff = now - dt
    
    if diff.days > 365:
        years = diff.days // 365
        return f"{years} year{'s' if years != 1 else ''} ago"
    elif diff.days > 30:
        months = diff.days // 30
        return f"{months} month{'s' if months != 1 else ''} ago"
    elif diff.days > 0:
        return f"{diff.days} day{'s' if diff.days != 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    else:
        return "just now"


def validate_json_schema(data: Dict, schema: Dict) -> Tuple[bool, List[str]]:
    """Simple JSON schema validation"""
    errors = []
    
    # Check required fields
    required_fields = schema.get('required', [])
    for field in required_fields:
        if field not in data:
            errors.append(f"Missing required field: {field}")
    
    # Check field types
    properties = schema.get('properties', {})
    for field, field_schema in properties.items():
        if field in data:
            expected_type = field_schema.get('type')
            actual_value = data[field]
            
            if expected_type == 'string' and not isinstance(actual_value, str):
                errors.append(f"Field '{field}' must be a string")
            elif expected_type == 'integer' and not isinstance(actual_value, int):
                errors.append(f"Field '{field}' must be an integer")
            elif expected_type == 'number' and not isinstance(actual_value, (int, float)):
                errors.append(f"Field '{field}' must be a number")
            elif expected_type == 'boolean' and not isinstance(actual_value, bool):
                errors.append(f"Field '{field}' must be a boolean")
            elif expected_type == 'array' and not isinstance(actual_value, list):
                errors.append(f"Field '{field}' must be an array")
            elif expected_type == 'object' and not isinstance(actual_value, dict):
                errors.append(f"Field '{field}' must be an object")
    
    return len(errors) == 0, errors
