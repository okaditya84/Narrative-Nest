"""
Session management for user authentication
"""
import os
import uuid
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict
from database.database import get_db


class SessionManager:
    """Manages user sessions"""
    
    def __init__(self):
        self.db = get_db()
        self.session_timeout = int(os.environ.get('SESSION_TIMEOUT', 3600))  # 1 hour default
    
    def generate_session_id(self, user_id: int) -> str:
        """Generate a unique session ID"""
        timestamp = str(datetime.now().timestamp())
        user_str = str(user_id)
        random_str = str(uuid.uuid4())
        
        # Create a hash from the combination
        session_data = f"{user_str}_{timestamp}_{random_str}"
        session_id = hashlib.sha256(session_data.encode()).hexdigest()
        
        return session_id
    
    def create_session(self, user_id: int) -> str:
        """Create a new session for user"""
        session_id = self.generate_session_id(user_id)
        expires_at = datetime.now() + timedelta(seconds=self.session_timeout)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Deactivate any existing sessions for this user
        cursor.execute('''
            UPDATE user_sessions 
            SET is_active = FALSE 
            WHERE user_id = ? AND is_active = TRUE
        ''', (user_id,))
        
        # Create new session
        cursor.execute('''
            INSERT INTO user_sessions (session_id, user_id, expires_at)
            VALUES (?, ?, ?)
        ''', (session_id, user_id, expires_at))
        
        conn.commit()
        conn.close()
        
        return session_id
    
    def validate_session(self, session_id: str) -> Optional[Dict]:
        """Validate session and return user data if valid"""
        if not session_id:
            return None
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get session with user data
        cursor.execute('''
            SELECT s.*, u.user_id, u.username, u.email, u.full_name, u.is_active as user_active
            FROM user_sessions s
            JOIN users u ON s.user_id = u.user_id
            WHERE s.session_id = ? AND s.is_active = TRUE
        ''', (session_id,))
        
        session = cursor.fetchone()
        conn.close()
        
        if not session:
            return None
        
        session_dict = dict(session)
        
        # Check if session has expired
        expires_at = datetime.fromisoformat(session_dict['expires_at'])
        if datetime.now() > expires_at:
            self.invalidate_session(session_id)
            return None
        
        # Check if user is still active
        if not session_dict.get('user_active', True):
            self.invalidate_session(session_id)
            return None
        
        return {
            'user_id': session_dict['user_id'],
            'username': session_dict['username'],
            'email': session_dict['email'],
            'full_name': session_dict['full_name'],
            'session_id': session_dict['session_id']
        }
    
    def invalidate_session(self, session_id: str) -> bool:
        """Invalidate a session"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE user_sessions 
            SET is_active = FALSE 
            WHERE session_id = ?
        ''', (session_id,))
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return success
    
    def invalidate_user_sessions(self, user_id: int) -> bool:
        """Invalidate all sessions for a user"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE user_sessions 
            SET is_active = FALSE 
            WHERE user_id = ? AND is_active = TRUE
        ''', (user_id,))
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return success
    
    def extend_session(self, session_id: str) -> bool:
        """Extend session expiry time"""
        new_expires_at = datetime.now() + timedelta(seconds=self.session_timeout)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE user_sessions 
            SET expires_at = ? 
            WHERE session_id = ? AND is_active = TRUE
        ''', (new_expires_at, session_id))
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return success
    
    def cleanup_expired_sessions(self):
        """Clean up expired sessions"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE user_sessions 
            SET is_active = FALSE 
            WHERE expires_at < ? AND is_active = TRUE
        ''', (datetime.now(),))
        
        cleaned_count = cursor.rowcount
        conn.commit()
        conn.close()
        
        return cleaned_count


# Global session manager instance
session_manager = SessionManager()


def get_session_manager():
    """Get session manager instance"""
    return session_manager
