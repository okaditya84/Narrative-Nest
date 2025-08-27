"""
Database connection and initialization
"""
import os
import sqlite3
from typing import Optional
from .models import DatabaseManager, User, Book, Chapter


class Database:
    """Main database class"""
    
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            db_path = os.environ.get('DATABASE_URL', 'ai_ebook_generator.db')
            # Remove sqlite:/// prefix if present
            if db_path.startswith('sqlite:///'):
                db_path = db_path[10:]
        
        self.db_manager = DatabaseManager(db_path)
        self.users = User(self.db_manager)
        self.books = Book(self.db_manager)
        self.chapters = Chapter(self.db_manager)
    
    def get_connection(self):
        """Get database connection"""
        return self.db_manager.get_connection()
    
    def close(self):
        """Close database connection (if needed)"""
        pass  # SQLite connections are closed after each operation


# Global database instance
db = Database()


def get_db():
    """Get database instance"""
    return db


def init_db(db_path: Optional[str] = None):
    """Initialize database"""
    global db
    db = Database(db_path)
    return db
