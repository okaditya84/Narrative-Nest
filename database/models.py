"""
Database models for AI E-book Generator
"""
import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any
import json


class DatabaseManager:
    def __init__(self, db_path: str = "ai_ebook_generator.db"):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable dict-like access
        return conn
    
    def init_database(self):
        """Initialize database with all required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                full_name VARCHAR(100),
                bio TEXT,
                profile_image VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE,
                is_verified BOOLEAN DEFAULT FALSE,
                preferences TEXT,  -- JSON string for user preferences
                total_books_created INTEGER DEFAULT 0,
                total_books_purchased INTEGER DEFAULT 0
            )
        ''')
        
        # User sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_sessions (
                session_id VARCHAR(255) PRIMARY KEY,
                user_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                is_active BOOLEAN DEFAULT TRUE,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # Books table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                book_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title VARCHAR(255) NOT NULL,
                description TEXT,
                author_id INTEGER NOT NULL,
                genre VARCHAR(100),
                status VARCHAR(50) DEFAULT 'draft',  -- draft, published, for_sale
                cover_image VARCHAR(255),
                price DECIMAL(10,2) DEFAULT 0.00,
                word_count INTEGER DEFAULT 0,
                chapter_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                published_at TIMESTAMP,
                is_free BOOLEAN DEFAULT FALSE,
                tags TEXT,  -- JSON array of tags
                rating DECIMAL(3,2) DEFAULT 0.00,
                total_reviews INTEGER DEFAULT 0,
                total_sales INTEGER DEFAULT 0,
                book_file_path VARCHAR(500),
                FOREIGN KEY (author_id) REFERENCES users (user_id)
            )
        ''')
        
        # Chapters table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chapters (
                chapter_id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                chapter_number INTEGER NOT NULL,
                title VARCHAR(255) NOT NULL,
                content TEXT NOT NULL,
                word_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status VARCHAR(50) DEFAULT 'draft',
                ai_generated BOOLEAN DEFAULT TRUE,
                generation_prompt TEXT,
                FOREIGN KEY (book_id) REFERENCES books (book_id),
                UNIQUE(book_id, chapter_number)
            )
        ''')
        
        # Book purchases table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS book_purchases (
                purchase_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                book_id INTEGER NOT NULL,
                purchase_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                amount_paid DECIMAL(10,2) NOT NULL,
                payment_method VARCHAR(50),
                transaction_id VARCHAR(255),
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                FOREIGN KEY (book_id) REFERENCES books (book_id),
                UNIQUE(user_id, book_id)
            )
        ''')
        
        # Book reviews table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS book_reviews (
                review_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                book_id INTEGER NOT NULL,
                rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
                review_text TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_verified_purchase BOOLEAN DEFAULT FALSE,
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                FOREIGN KEY (book_id) REFERENCES books (book_id),
                UNIQUE(user_id, book_id)
            )
        ''')
        
        # Book generation sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS generation_sessions (
                session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                book_id INTEGER,
                session_type VARCHAR(50) NOT NULL,  -- book_creation, chapter_generation, etc.
                prompt_data TEXT,  -- JSON string of prompts and settings
                status VARCHAR(50) DEFAULT 'active',  -- active, completed, failed
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                error_message TEXT,
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                FOREIGN KEY (book_id) REFERENCES books (book_id)
            )
        ''')
        
        # Marketplace categories table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                category_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(100) UNIQUE NOT NULL,
                description TEXT,
                parent_category_id INTEGER,
                is_active BOOLEAN DEFAULT TRUE,
                FOREIGN KEY (parent_category_id) REFERENCES categories (category_id)
            )
        ''')
        
        # Book categories relationship table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS book_categories (
                book_id INTEGER NOT NULL,
                category_id INTEGER NOT NULL,
                PRIMARY KEY (book_id, category_id),
                FOREIGN KEY (book_id) REFERENCES books (book_id),
                FOREIGN KEY (category_id) REFERENCES categories (category_id)
            )
        ''')
        
        # User favorites table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_favorites (
                user_id INTEGER NOT NULL,
                book_id INTEGER NOT NULL,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, book_id),
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                FOREIGN KEY (book_id) REFERENCES books (book_id)
            )
        ''')
        
        # API usage tracking table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS api_usage (
                usage_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                endpoint VARCHAR(100) NOT NULL,
                request_count INTEGER DEFAULT 1,
                date DATE DEFAULT (DATE('now')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                UNIQUE(user_id, endpoint, date)
            )
        ''')
        
        conn.commit()
        conn.close()


class User:
    """User model for database operations"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def create_user(self, username: str, email: str, password_hash: str, 
                   full_name: str = None, bio: str = None) -> Optional[int]:
        """Create a new user"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, full_name, bio)
                VALUES (?, ?, ?, ?, ?)
            ''', (username, email, password_hash, full_name, bio))
            
            user_id = cursor.lastrowid
            conn.commit()
            return user_id
        except sqlite3.IntegrityError:
            return None
        finally:
            conn.close()
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        conn.close()
        
        return dict(user) if user else None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        user = cursor.fetchone()
        conn.close()
        
        return dict(user) if user else None
    
    def update_user(self, user_id: int, **kwargs) -> bool:
        """Update user information"""
        if not kwargs:
            return False
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Build dynamic update query
        set_clause = ', '.join([f"{key} = ?" for key in kwargs.keys()])
        values = list(kwargs.values()) + [user_id]
        
        cursor.execute(f'''
            UPDATE users 
            SET {set_clause}, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        ''', values)
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return success


class Book:
    """Book model for database operations"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def create_book(self, title: str, author_id: int, description: str = None, 
                   genre: str = None) -> Optional[int]:
        """Create a new book"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO books (title, author_id, description, genre)
            VALUES (?, ?, ?, ?)
        ''', (title, author_id, description, genre))
        
        book_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return book_id
    
    def get_book(self, book_id: int) -> Optional[Dict]:
        """Get book by ID"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.*, u.username as author_name 
            FROM books b 
            JOIN users u ON b.author_id = u.user_id 
            WHERE b.book_id = ?
        ''', (book_id,))
        
        book = cursor.fetchone()
        conn.close()
        
        return dict(book) if book else None
    
    def get_user_books(self, user_id: int) -> List[Dict]:
        """Get all books by a user"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM books 
            WHERE author_id = ? 
            ORDER BY created_at DESC
        ''', (user_id,))
        
        books = cursor.fetchall()
        conn.close()
        
        return [dict(book) for book in books]
    
    def get_marketplace_books(self, limit: int = 50, offset: int = 0) -> List[Dict]:
        """Get books available in marketplace"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.*, u.username as author_name 
            FROM books b 
            JOIN users u ON b.author_id = u.user_id 
            WHERE b.status = 'for_sale' 
            ORDER BY b.created_at DESC 
            LIMIT ? OFFSET ?
        ''', (limit, offset))
        
        books = cursor.fetchall()
        conn.close()
        
        return [dict(book) for book in books]
    
    def update_book(self, book_id: int, **kwargs) -> bool:
        """Update book information"""
        if not kwargs:
            return False
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        set_clause = ', '.join([f"{key} = ?" for key in kwargs.keys()])
        values = list(kwargs.values()) + [book_id]
        
        cursor.execute(f'''
            UPDATE books 
            SET {set_clause}, updated_at = CURRENT_TIMESTAMP
            WHERE book_id = ?
        ''', values)
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return success


class Chapter:
    """Chapter model for database operations"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def create_chapter(self, book_id: int, chapter_number: int, title: str, 
                      content: str, generation_prompt: str = None) -> Optional[int]:
        """Create a new chapter"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        word_count = len(content.split())
        
        cursor.execute('''
            INSERT INTO chapters (book_id, chapter_number, title, content, 
                                word_count, generation_prompt)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (book_id, chapter_number, title, content, word_count, generation_prompt))
        
        chapter_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return chapter_id
    
    def get_book_chapters(self, book_id: int) -> List[Dict]:
        """Get all chapters for a book"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM chapters 
            WHERE book_id = ? 
            ORDER BY chapter_number
        ''', (book_id,))
        
        chapters = cursor.fetchall()
        conn.close()
        
        return [dict(chapter) for chapter in chapters]
    
    def update_chapter(self, chapter_id: int, **kwargs) -> bool:
        """Update chapter information"""
        if not kwargs:
            return False
        
        # Auto-calculate word count if content is updated
        if 'content' in kwargs:
            kwargs['word_count'] = len(kwargs['content'].split())
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        set_clause = ', '.join([f"{key} = ?" for key in kwargs.keys()])
        values = list(kwargs.values()) + [chapter_id]
        
        cursor.execute(f'''
            UPDATE chapters 
            SET {set_clause}, updated_at = CURRENT_TIMESTAMP
            WHERE chapter_id = ?
        ''', values)
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return success
