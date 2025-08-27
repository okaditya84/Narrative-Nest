"""
Input validation utilities
"""
import re
from typing import Tuple, List, Optional, Any


def validate_email(email: str) -> Tuple[bool, str]:
    """Validate email format"""
    if not email:
        return False, "Email is required"
    
    # Basic email regex pattern
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(pattern, email):
        return False, "Invalid email format"
    
    if len(email) > 254:
        return False, "Email is too long"
    
    return True, "Email is valid"


def validate_username(username: str) -> Tuple[bool, str]:
    """Validate username format"""
    if not username:
        return False, "Username is required"
    
    if len(username) < 3:
        return False, "Username must be at least 3 characters long"
    
    if len(username) > 50:
        return False, "Username must be less than 50 characters"
    
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "Username can only contain letters, numbers, and underscores"
    
    return True, "Username is valid"


def validate_password(password: str) -> Tuple[bool, str]:
    """Validate password strength"""
    if not password:
        return False, "Password is required"
    
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if len(password) > 128:
        return False, "Password is too long"
    
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r"\d", password):
        return False, "Password must contain at least one number"
    
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "Password must contain at least one special character"
    
    return True, "Password is strong"


def validate_book_title(title: str) -> Tuple[bool, str]:
    """Validate book title"""
    if not title:
        return False, "Book title is required"
    
    if len(title.strip()) < 3:
        return False, "Book title must be at least 3 characters long"
    
    if len(title) > 255:
        return False, "Book title is too long (max 255 characters)"
    
    # Check for invalid characters
    if re.search(r'[<>:"/\\|?*]', title):
        return False, "Book title contains invalid characters"
    
    return True, "Book title is valid"


def validate_book_description(description: str) -> Tuple[bool, str]:
    """Validate book description"""
    if not description:
        return False, "Book description is required"
    
    if len(description.strip()) < 10:
        return False, "Book description must be at least 10 characters long"
    
    if len(description) > 2000:
        return False, "Book description is too long (max 2000 characters)"
    
    return True, "Book description is valid"


def validate_genre(genre: str, valid_genres: List[str] = None) -> Tuple[bool, str]:
    """Validate book genre"""
    if not genre:
        return False, "Genre is required"
    
    if valid_genres is None:
        valid_genres = [
            'Fiction', 'Non-Fiction', 'Mystery', 'Romance', 'Science Fiction',
            'Fantasy', 'Thriller', 'Biography', 'Self-Help', 'Business',
            'Technology', 'Health', 'Travel', 'History', 'Education',
            'Children', 'Young Adult', 'Poetry', 'Drama', 'Horror'
        ]
    
    if genre not in valid_genres:
        return False, f"Invalid genre. Must be one of: {', '.join(valid_genres)}"
    
    return True, "Genre is valid"


def validate_target_audience(audience: str, valid_audiences: List[str] = None) -> Tuple[bool, str]:
    """Validate target audience"""
    if not audience:
        return False, "Target audience is required"
    
    if valid_audiences is None:
        valid_audiences = [
            'Children (5-12)', 'Teenagers (13-17)', 'Young Adults (18-25)',
            'Adults (26-50)', 'Seniors (50+)', 'General Audience',
            'Professionals', 'Students', 'Beginners', 'Intermediate', 'Advanced'
        ]
    
    if audience not in valid_audiences:
        return False, f"Invalid target audience. Must be one of: {', '.join(valid_audiences)}"
    
    return True, "Target audience is valid"


def validate_chapter_count(count: Any) -> Tuple[bool, str, int]:
    """Validate chapter count"""
    try:
        count = int(count)
    except (ValueError, TypeError):
        return False, "Chapter count must be a number", 0
    
    if count < 1:
        return False, "Chapter count must be at least 1", 0
    
    if count > 50:
        return False, "Chapter count cannot exceed 50", 0
    
    return True, "Chapter count is valid", count


def validate_words_per_chapter(words: Any) -> Tuple[bool, str, int]:
    """Validate words per chapter"""
    try:
        words = int(words)
    except (ValueError, TypeError):
        return False, "Words per chapter must be a number", 0
    
    if words < 100:
        return False, "Words per chapter must be at least 100", 0
    
    if words > 5000:
        return False, "Words per chapter cannot exceed 5000", 0
    
    return True, "Words per chapter is valid", words


def validate_price(price: Any) -> Tuple[bool, str, float]:
    """Validate book price"""
    try:
        price = float(price)
    except (ValueError, TypeError):
        return False, "Price must be a number", 0.0
    
    if price < 0:
        return False, "Price cannot be negative", 0.0
    
    if price > 999.99:
        return False, "Price cannot exceed $999.99", 0.0
    
    # Round to 2 decimal places
    price = round(price, 2)
    
    return True, "Price is valid", price


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for file system compatibility"""
    # Remove or replace invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove leading/trailing whitespace and dots
    filename = filename.strip(' .')
    
    # Limit length
    if len(filename) > 255:
        filename = filename[:255]
    
    # Ensure it's not empty
    if not filename:
        filename = "untitled"
    
    return filename


def validate_file_upload(file, allowed_extensions: List[str] = None, max_size: int = None) -> Tuple[bool, str]:
    """Validate file upload"""
    if not file:
        return False, "No file provided"
    
    if allowed_extensions:
        file_ext = file.name.split('.')[-1].lower() if '.' in file.name else ''
        if file_ext not in allowed_extensions:
            return False, f"File type not allowed. Allowed types: {', '.join(allowed_extensions)}"
    
    if max_size and hasattr(file, 'size'):
        if file.size > max_size:
            return False, f"File size exceeds maximum allowed size of {max_size / (1024*1024):.1f} MB"
    
    return True, "File is valid"


def validate_search_query(query: str) -> Tuple[bool, str]:
    """Validate search query"""
    if not query:
        return False, "Search query is required"
    
    if len(query.strip()) < 2:
        return False, "Search query must be at least 2 characters long"
    
    if len(query) > 200:
        return False, "Search query is too long (max 200 characters)"
    
    # Check for SQL injection patterns (basic)
    dangerous_patterns = [
        'drop table', 'delete from', 'insert into', 'update set',
        'select *', 'union select', '--', ';'
    ]
    
    query_lower = query.lower()
    for pattern in dangerous_patterns:
        if pattern in query_lower:
            return False, "Invalid characters in search query"
    
    return True, "Search query is valid"


def validate_rating(rating: Any) -> Tuple[bool, str, int]:
    """Validate rating (1-5)"""
    try:
        rating = int(rating)
    except (ValueError, TypeError):
        return False, "Rating must be a number", 0
    
    if rating < 1 or rating > 5:
        return False, "Rating must be between 1 and 5", 0
    
    return True, "Rating is valid", rating


def validate_review_text(text: str) -> Tuple[bool, str]:
    """Validate review text"""
    if not text:
        return False, "Review text is required"
    
    if len(text.strip()) < 10:
        return False, "Review must be at least 10 characters long"
    
    if len(text) > 1000:
        return False, "Review is too long (max 1000 characters)"
    
    return True, "Review text is valid"


class ValidationError(Exception):
    """Custom validation error exception"""
    pass


def validate_or_raise(validation_func, *args, **kwargs):
    """Helper function to raise ValidationError if validation fails"""
    result = validation_func(*args, **kwargs)
    
    if isinstance(result, tuple) and len(result) >= 2:
        is_valid, message = result[0], result[1]
        if not is_valid:
            raise ValidationError(message)
        return result[2] if len(result) > 2 else True
    
    return result
