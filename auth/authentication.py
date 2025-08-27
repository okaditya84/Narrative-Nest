"""
User authentication system
"""
import bcrypt
import re
from typing import Optional, Dict, Tuple
from email_validator import validate_email, EmailNotValidError
from database.database import get_db


class AuthenticationManager:
    """Handles user authentication operations"""
    
    def __init__(self):
        self.db = get_db()
    
    def validate_email_format(self, email: str) -> bool:
        """Validate email format"""
        try:
            # Validate email format only, not deliverability (for testing)
            validate_email(email, check_deliverability=False)
            return True
        except EmailNotValidError:
            return False
    
    def validate_password_strength(self, password: str) -> Tuple[bool, str]:
        """Validate password strength"""
        if len(password) < 8:
            return False, "Password must be at least 8 characters long"
        
        if not re.search(r"[A-Z]", password):
            return False, "Password must contain at least one uppercase letter"
        
        if not re.search(r"[a-z]", password):
            return False, "Password must contain at least one lowercase letter"
        
        if not re.search(r"\d", password):
            return False, "Password must contain at least one number"
        
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            return False, "Password must contain at least one special character"
        
        return True, "Password is strong"
    
    def validate_username(self, username: str) -> Tuple[bool, str]:
        """Validate username format"""
        if len(username) < 3:
            return False, "Username must be at least 3 characters long"
        
        if len(username) > 50:
            return False, "Username must be less than 50 characters"
        
        if not re.match(r"^[a-zA-Z0-9_]+$", username):
            return False, "Username can only contain letters, numbers, and underscores"
        
        # Check if username is already taken
        existing_user = self.get_user_by_username(username)
        if existing_user:
            return False, "Username is already taken"
        
        return True, "Username is valid"
    
    def hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt()
        password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
        return password_hash.decode('utf-8')
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Get user by username"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        
        return dict(user) if user else None
    
    def register_user(self, username: str, email: str, password: str, 
                     full_name: str = None, bio: str = None) -> Tuple[bool, str, Optional[int]]:
        """Register a new user"""
        
        # Validate email
        if not self.validate_email_format(email):
            return False, "Invalid email format", None
        
        # Check if email is already registered
        existing_user = self.db.users.get_user_by_email(email)
        if existing_user:
            return False, "Email is already registered", None
        
        # Validate username
        username_valid, username_msg = self.validate_username(username)
        if not username_valid:
            return False, username_msg, None
        
        # Validate password
        password_valid, password_msg = self.validate_password_strength(password)
        if not password_valid:
            return False, password_msg, None
        
        # Hash password
        password_hash = self.hash_password(password)
        
        # Create user
        user_id = self.db.users.create_user(
            username=username,
            email=email,
            password_hash=password_hash,
            full_name=full_name,
            bio=bio
        )
        
        if user_id:
            return True, "User registered successfully", user_id
        else:
            return False, "Failed to create user", None
    
    def authenticate_user(self, email: str, password: str) -> Tuple[bool, str, Optional[Dict]]:
        """Authenticate user login"""
        
        # Get user by email
        user = self.db.users.get_user_by_email(email)
        if not user:
            return False, "Invalid email or password", None
        
        # Check if user is active
        if not user.get('is_active', True):
            return False, "Account is deactivated", None
        
        # Verify password
        if not self.verify_password(password, user['password_hash']):
            return False, "Invalid email or password", None
        
        # Remove password hash from returned user data
        user_data = {k: v for k, v in user.items() if k != 'password_hash'}
        
        return True, "Login successful", user_data
    
    def update_user_profile(self, user_id: int, **kwargs) -> Tuple[bool, str]:
        """Update user profile information"""
        
        # Remove sensitive fields that shouldn't be updated this way
        sensitive_fields = ['password_hash', 'user_id', 'created_at']
        for field in sensitive_fields:
            kwargs.pop(field, None)
        
        # Validate email if being updated
        if 'email' in kwargs:
            if not self.validate_email_format(kwargs['email']):
                return False, "Invalid email format"
            
            # Check if email is already taken by another user
            existing_user = self.db.users.get_user_by_email(kwargs['email'])
            if existing_user and existing_user['user_id'] != user_id:
                return False, "Email is already registered"
        
        # Validate username if being updated
        if 'username' in kwargs:
            existing_user = self.get_user_by_username(kwargs['username'])
            if existing_user and existing_user['user_id'] != user_id:
                return False, "Username is already taken"
        
        # Update user
        success = self.db.users.update_user(user_id, **kwargs)
        
        if success:
            return True, "Profile updated successfully"
        else:
            return False, "Failed to update profile"
    
    def change_password(self, user_id: int, current_password: str, 
                       new_password: str) -> Tuple[bool, str]:
        """Change user password"""
        
        # Get current user
        user = self.db.users.get_user_by_id(user_id)
        if not user:
            return False, "User not found"
        
        # Verify current password
        if not self.verify_password(current_password, user['password_hash']):
            return False, "Current password is incorrect"
        
        # Validate new password
        password_valid, password_msg = self.validate_password_strength(new_password)
        if not password_valid:
            return False, password_msg
        
        # Hash new password
        new_password_hash = self.hash_password(new_password)
        
        # Update password
        success = self.db.users.update_user(user_id, password_hash=new_password_hash)
        
        if success:
            return True, "Password changed successfully"
        else:
            return False, "Failed to change password"


# Global authentication manager instance
auth_manager = AuthenticationManager()


def get_auth_manager():
    """Get authentication manager instance"""
    return auth_manager
