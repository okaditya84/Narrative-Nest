"""
Seed data for testing the AI E-book Generator
"""
import bcrypt
from .database import get_db


def create_sample_data():
    """Create sample data for testing"""
    db = get_db()
    
    # Create sample users
    password = "password123"
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    # Sample authors
    authors = [
        {
            'username': 'john_author',
            'email': 'john@example.com',
            'password_hash': password_hash,
            'full_name': 'John Smith',
            'bio': 'Passionate fiction writer with 10 years of experience.'
        },
        {
            'username': 'jane_writer',
            'email': 'jane@example.com',
            'password_hash': password_hash,
            'full_name': 'Jane Doe',
            'bio': 'Science fiction and fantasy enthusiast and author.'
        },
        {
            'username': 'demo_user',
            'email': 'demo@example.com',
            'password_hash': password_hash,
            'full_name': 'Demo User',
            'bio': 'Just testing the platform.'
        }
    ]
    
    author_ids = []
    for author in authors:
        user_id = db.users.create_user(**author)
        if user_id:
            author_ids.append(user_id)
    
    # Create sample books
    if author_ids:
        sample_books = [
            {
                'title': 'The AI Revolution',
                'author_id': author_ids[0],
                'description': 'A comprehensive guide to understanding artificial intelligence and its impact on society.',
                'genre': 'Technology'
            },
            {
                'title': 'Mystery of the Digital Age',
                'author_id': author_ids[1],
                'description': 'A thrilling mystery novel set in the modern digital world.',
                'genre': 'Mystery'
            },
            {
                'title': 'Space Exploration Chronicles',
                'author_id': author_ids[1],
                'description': 'An epic science fiction adventure spanning galaxies.',
                'genre': 'Science Fiction'
            }
        ]
        
        book_ids = []
        for book in sample_books:
            book_id = db.books.create_book(**book)
            if book_id:
                book_ids.append(book_id)
                
                # Update book status for marketplace
                db.books.update_book(book_id, status='for_sale', price=9.99)
        
        # Create sample chapters
        if book_ids:
            sample_chapters = [
                {
                    'book_id': book_ids[0],
                    'chapter_number': 1,
                    'title': 'Introduction to AI',
                    'content': '''Artificial Intelligence has transformed our world in ways we never imagined. From simple algorithms to complex neural networks, AI has become an integral part of our daily lives.

In this chapter, we'll explore the foundations of AI, its history, and the key concepts that drive modern AI systems. We'll also discuss the ethical implications and the future of AI technology.

The journey of AI began in the 1950s with simple rule-based systems and has evolved into sophisticated machine learning models that can understand language, recognize images, and even create art.'''
                },
                {
                    'book_id': book_ids[0],
                    'chapter_number': 2,
                    'title': 'Machine Learning Fundamentals',
                    'content': '''Machine Learning is a subset of AI that focuses on creating systems that can learn and improve from experience without being explicitly programmed for every task.

There are three main types of machine learning:
1. Supervised Learning - Learning from labeled examples
2. Unsupervised Learning - Finding patterns in data without labels
3. Reinforcement Learning - Learning through trial and error

Each type has its own applications and use cases, and understanding these fundamentals is crucial for anyone working with AI systems.'''
                },
                {
                    'book_id': book_ids[1],
                    'chapter_number': 1,
                    'title': 'The Digital Crime',
                    'content': '''Detective Sarah Chen stared at the computer screen, trying to make sense of the digital breadcrumbs left behind by the cybercriminal. The hack had been sophisticated, almost too sophisticated for a typical crime.

The victim, a prominent tech executive, claimed that sensitive corporate data had been stolen, but something didn't add up. The digital footprints seemed deliberately placed, as if someone wanted them to be found.

As Sarah delved deeper into the investigation, she realized that this case would challenge everything she knew about digital forensics and criminal psychology.'''
                }
            ]
            
            for chapter in sample_chapters:
                db.chapters.create_chapter(**chapter)
    
    print("Sample data created successfully!")


if __name__ == "__main__":
    create_sample_data()
