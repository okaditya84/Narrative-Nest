"""
AI-powered book generation engine
"""
import os
import json
import time
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
from dataclasses import dataclass
from database.database import get_db
from .groq_client import get_groq_client, GenerationSettings


@dataclass
class BookGenerationRequest:
    """Request structure for book generation"""
    topic: str
    genre: str
    target_audience: str
    writing_style: str = "engaging"
    chapter_count: int = 10
    words_per_chapter: int = 1500
    user_id: int = None
    custom_instructions: str = ""


@dataclass
class GenerationProgress:
    """Track generation progress"""
    total_steps: int
    completed_steps: int
    current_step: str
    estimated_time_remaining: int  # seconds
    errors: List[str]


class BookGenerator:
    """Main book generation engine"""
    
    def __init__(self):
        self.db = get_db()
        self.groq_client = get_groq_client()
        self.generation_sessions = {}  # Track active generation sessions
    
    def create_generation_session(self, user_id: int, request: BookGenerationRequest) -> str:
        """Create a new generation session"""
        session_id = f"gen_{user_id}_{int(time.time())}"
        
        # Store session in database
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        prompt_data = {
            'topic': request.topic,
            'genre': request.genre,
            'target_audience': request.target_audience,
            'writing_style': request.writing_style,
            'chapter_count': request.chapter_count,
            'words_per_chapter': request.words_per_chapter,
            'custom_instructions': request.custom_instructions
        }
        
        cursor.execute('''
            INSERT INTO generation_sessions (user_id, session_type, prompt_data, status)
            VALUES (?, ?, ?, ?)
        ''', (user_id, 'book_creation', json.dumps(prompt_data), 'active'))
        
        conn.commit()
        conn.close()
        
        # Initialize progress tracking
        self.generation_sessions[session_id] = GenerationProgress(
            total_steps=request.chapter_count + 3,  # outline + chapters + finalization
            completed_steps=0,
            current_step="Initializing",
            estimated_time_remaining=0,
            errors=[]
        )
        
        return session_id
    
    def get_generation_progress(self, session_id: str) -> Optional[GenerationProgress]:
        """Get progress of a generation session"""
        return self.generation_sessions.get(session_id)
    
    def generate_book_async(self, request: BookGenerationRequest, session_id: str) -> Dict:
        """Generate a complete book asynchronously"""
        try:
            progress = self.generation_sessions[session_id]
            
            # Step 1: Generate outline
            progress.current_step = "Creating book outline..."
            outline = self.generate_outline(request)
            progress.completed_steps += 1
            
            # Step 2: Create book record
            progress.current_step = "Setting up book structure..."
            book_id = self.create_book_record(request.user_id, outline)
            progress.completed_steps += 1
            
            # Step 3: Generate chapters
            chapters = []
            for i, chapter_info in enumerate(outline['chapters']):
                progress.current_step = f"Writing Chapter {i+1}: {chapter_info['title']}"
                
                chapter_content = self.generate_chapter(
                    book_title=outline['title'],
                    chapter_info=chapter_info,
                    previous_chapters=[ch['content'] for ch in chapters[-2:]] if chapters else [],
                    request=request
                )
                
                # Save chapter to database
                chapter_id = self.db.chapters.create_chapter(
                    book_id=book_id,
                    chapter_number=chapter_info['chapter_number'],
                    title=chapter_info['title'],
                    content=chapter_content,
                    generation_prompt=f"Topic: {request.topic}, Style: {request.writing_style}"
                )
                
                chapters.append({
                    'chapter_id': chapter_id,
                    'title': chapter_info['title'],
                    'content': chapter_content
                })
                
                progress.completed_steps += 1
                
                # Add delay to respect rate limits
                time.sleep(2)
            
            # Step 4: Finalize book
            progress.current_step = "Finalizing book..."
            self.finalize_book(book_id, outline, chapters)
            progress.completed_steps += 1
            progress.current_step = "Complete!"
            
            # Update session status
            self.update_session_status(session_id, 'completed', book_id)
            
            return {
                'success': True,
                'book_id': book_id,
                'outline': outline,
                'chapters': len(chapters),
                'message': 'Book generated successfully!'
            }
            
        except Exception as e:
            progress.errors.append(str(e))
            progress.current_step = f"Error: {str(e)}"
            self.update_session_status(session_id, 'failed', error_message=str(e))
            
            return {
                'success': False,
                'error': str(e),
                'message': 'Book generation failed'
            }
    
    def generate_outline(self, request: BookGenerationRequest) -> Dict:
        """Generate book outline"""
        try:
            outline = self.groq_client.generate_book_outline(
                topic=request.topic,
                genre=request.genre,
                target_audience=request.target_audience,
                chapter_count=request.chapter_count
            )
            
            # Ensure outline has required fields
            if 'title' not in outline:
                outline['title'] = f"A Complete Guide to {request.topic}"
            
            if 'description' not in outline:
                outline['description'] = self.groq_client.generate_book_description(
                    outline['title'], outline
                )
            
            return outline
            
        except Exception as e:
            # Fallback outline generation
            return self.create_fallback_outline(request)
    
    def create_fallback_outline(self, request: BookGenerationRequest) -> Dict:
        """Create a fallback outline if AI generation fails"""
        chapters = []
        for i in range(1, request.chapter_count + 1):
            chapters.append({
                'chapter_number': i,
                'title': f"Chapter {i}: Exploring {request.topic} - Part {i}",
                'summary': f"This chapter delves into important aspects of {request.topic}."
            })
        
        return {
            'title': f"The Complete Guide to {request.topic}",
            'description': f"An engaging {request.genre} book about {request.topic} for {request.target_audience}.",
            'genre': request.genre,
            'target_audience': request.target_audience,
            'chapters': chapters
        }
    
    def generate_chapter(self, book_title: str, chapter_info: Dict, 
                        previous_chapters: List[str], request: BookGenerationRequest) -> str:
        """Generate content for a single chapter"""
        try:
            content = self.groq_client.generate_chapter_content(
                book_title=book_title,
                chapter_title=chapter_info['title'],
                chapter_summary=chapter_info['summary'],
                previous_chapters=previous_chapters,
                writing_style=request.writing_style,
                word_count=request.words_per_chapter
            )
            
            # Add custom instructions if provided
            if request.custom_instructions:
                improvement_prompt = f"Enhance this chapter with the following instructions: {request.custom_instructions}"
                content = self.groq_client.improve_content(content, improvement_prompt)
            
            return content
            
        except Exception as e:
            # Fallback content generation
            return self.create_fallback_chapter(chapter_info, request)
    
    def create_fallback_chapter(self, chapter_info: Dict, request: BookGenerationRequest) -> str:
        """Create fallback chapter content"""
        return f"""
# {chapter_info['title']}

{chapter_info['summary']}

This chapter provides valuable insights into {request.topic}. The content has been designed for {request.target_audience} and follows the {request.writing_style} style.

## Introduction

Welcome to this chapter of our comprehensive exploration of {request.topic}. In this section, we'll dive deep into the concepts and practical applications that will help you understand this subject better.

## Key Concepts

The main ideas we'll cover in this chapter include fundamental principles and advanced techniques that are essential for mastering {request.topic}.

## Practical Applications

Throughout this chapter, you'll discover real-world examples and actionable strategies that you can apply immediately.

## Summary

This chapter has provided you with a solid foundation in the key aspects of {request.topic}. The insights and techniques discussed here will serve as building blocks for the more advanced topics we'll explore in upcoming chapters.

As we continue our journey through this book, each chapter will build upon the previous ones, creating a comprehensive understanding of {request.topic} that will benefit {request.target_audience} in their learning journey.
"""
    
    def create_book_record(self, user_id: int, outline: Dict) -> int:
        """Create book record in database"""
        book_id = self.db.books.create_book(
            title=outline['title'],
            author_id=user_id,
            description=outline['description'],
            genre=outline.get('genre', 'Non-fiction')
        )
        
        return book_id
    
    def finalize_book(self, book_id: int, outline: Dict, chapters: List[Dict]):
        """Finalize book with metadata"""
        total_words = sum(len(ch['content'].split()) for ch in chapters)
        
        self.db.books.update_book(
            book_id,
            word_count=total_words,
            chapter_count=len(chapters),
            status='draft'
        )
        
        # Update user's book count
        book = self.db.books.get_book(book_id)
        if book:
            user = self.db.users.get_user_by_id(book['author_id'])
            if user:
                new_count = user.get('total_books_created', 0) + 1
                self.db.users.update_user(book['author_id'], total_books_created=new_count)
    
    def update_session_status(self, session_id: str, status: str, book_id: int = None, error_message: str = None):
        """Update generation session status"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        if status == 'completed':
            cursor.execute('''
                UPDATE generation_sessions 
                SET status = ?, book_id = ?, completed_at = CURRENT_TIMESTAMP
                WHERE session_id = ?
            ''', (status, book_id, session_id))
        else:
            cursor.execute('''
                UPDATE generation_sessions 
                SET status = ?, error_message = ?
                WHERE session_id = ?
            ''', (status, error_message, session_id))
        
        conn.commit()
        conn.close()
    
    def generate_single_chapter(self, book_id: int, chapter_number: int, 
                               title: str, summary: str, user_id: int) -> Tuple[bool, str, Optional[int]]:
        """Generate a single chapter for an existing book"""
        try:
            book = self.db.books.get_book(book_id)
            if not book:
                return False, "Book not found", None
            
            if book['author_id'] != user_id:
                return False, "Unauthorized", None
            
            # Get previous chapters for context
            existing_chapters = self.db.chapters.get_book_chapters(book_id)
            previous_chapters = [ch['content'] for ch in existing_chapters[-2:]] if existing_chapters else []
            
            # Generate content
            content = self.groq_client.generate_chapter_content(
                book_title=book['title'],
                chapter_title=title,
                chapter_summary=summary,
                previous_chapters=previous_chapters,
                writing_style="engaging",
                word_count=1500
            )
            
            # Save chapter
            chapter_id = self.db.chapters.create_chapter(
                book_id=book_id,
                chapter_number=chapter_number,
                title=title,
                content=content,
                generation_prompt=f"Single chapter generation for book: {book['title']}"
            )
            
            # Update book metadata
            chapters = self.db.chapters.get_book_chapters(book_id)
            total_words = sum(len(ch['content'].split()) for ch in chapters)
            
            self.db.books.update_book(
                book_id,
                word_count=total_words,
                chapter_count=len(chapters)
            )
            
            return True, "Chapter generated successfully", chapter_id
            
        except Exception as e:
            return False, f"Failed to generate chapter: {str(e)}", None


# Global book generator instance
book_generator = None


def get_book_generator():
    """Get book generator instance"""
    global book_generator
    if book_generator is None:
        book_generator = BookGenerator()
    return book_generator
