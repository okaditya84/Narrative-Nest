"""
Dashboard page for user overview and stats
"""
import streamlit as st
from typing import Dict, List
from database.database import get_db
from ui.styles import DASHBOARD_CSS
from ui.components import (
    render_header, render_stats_dashboard, render_activity_feed,
    render_book_card, render_feature_highlight, render_empty_state
)
from utils.helpers import format_datetime, calculate_reading_time


def render_dashboard():
    """Render user dashboard"""
    st.markdown(DASHBOARD_CSS, unsafe_allow_html=True)
    
    user = st.session_state.user
    db = get_db()
    
    # Dashboard header
    render_header(
        title=f"Welcome back, {user['username']}!",
        subtitle="Your creative journey continues here"
    )
    
    # Get user statistics
    stats = get_user_stats(user['user_id'])
    
    # Render stats dashboard
    render_stats_dashboard(stats)
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        render_recent_books()
        render_quick_actions()
    
    with col2:
        render_activity_section()
        render_tips_section()


def get_user_stats(user_id: int) -> Dict:
    """Get user statistics"""
    db = get_db()
    
    # Get user's books
    user_books = db.books.get_user_books(user_id)
    
    # Calculate stats
    total_books = len(user_books)
    published_books = len([book for book in user_books if book.get('status') == 'published'])
    draft_books = len([book for book in user_books if book.get('status') == 'draft'])
    total_words = sum(book.get('word_count', 0) for book in user_books)
    
    # Books for sale
    books_for_sale = len([book for book in user_books if book.get('status') == 'for_sale'])
    
    return {
        "Total Books": {
            "value": total_books,
            "title": "Total Books",
            "delta": "+1 this month" if total_books > 0 else None
        },
        "Published": {
            "value": published_books,
            "title": "Published Books"
        },
        "Drafts": {
            "value": draft_books,
            "title": "Draft Books"
        },
        "Total Words": {
            "value": f"{total_words:,}",
            "title": "Words Written"
        },
        "For Sale": {
            "value": books_for_sale,
            "title": "Books for Sale"
        }
    }


def render_recent_books():
    """Render recent books section"""
    st.markdown("### 📚 Your Recent Books")
    
    user = st.session_state.user
    db = get_db()
    
    user_books = db.books.get_user_books(user['user_id'])
    
    if not user_books:
        render_empty_state(
            title="No Books Yet",
            description="Start your journey by creating your first AI-powered book!",
            icon="📖",
            action_text="Create Your First Book",
            action_callback=lambda: setattr(st.session_state, 'current_page', 'Create Book')
        )
        return
    
    # Show up to 3 recent books
    recent_books = user_books[:3]
    
    for book in recent_books:
        with st.container():
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col1:
                # Book cover placeholder
                st.markdown(f"""
                <div style="
                    width: 80px;
                    height: 100px;
                    background: linear-gradient(45deg, #667eea, #764ba2);
                    border-radius: 8px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    color: white;
                    font-weight: 600;
                    font-size: 12px;
                    text-align: center;
                    margin: 10px 0;
                ">
                    📖
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"**{book['title']}**")
                st.markdown(f"Status: {book.get('status', 'draft').title()}")
                if book.get('word_count'):
                    reading_time = calculate_reading_time(book['word_count'])
                    st.markdown(f"📚 {book['word_count']} words • {reading_time}")
                if book.get('chapter_count'):
                    st.markdown(f"📝 {book['chapter_count']} chapters")
                st.markdown(f"Updated: {format_datetime(book.get('updated_at', ''), 'short')}")
            
            with col3:
                if st.button("Edit", key=f"edit_book_{book['book_id']}"):
                    st.session_state.editing_book_id = book['book_id']
                    st.session_state.current_page = "Create Book"
                    st.rerun()
                
                if book.get('status') == 'draft':
                    if st.button("Publish", key=f"publish_book_{book['book_id']}"):
                        publish_book(book['book_id'])
            
            st.markdown("---")


def render_quick_actions():
    """Render quick actions section"""
    st.markdown("### ⚡ Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        render_feature_highlight(
            title="Create New Book",
            description="Start writing with AI assistance",
            icon="✍️",
            button_text="Start Writing",
            button_callback=lambda: setattr(st.session_state, 'current_page', 'Create Book')
        )
    
    with col2:
        render_feature_highlight(
            title="Browse Marketplace",
            description="Discover books from other authors",
            icon="🛒",
            button_text="Browse Now",
            button_callback=lambda: setattr(st.session_state, 'current_page', 'Marketplace')
        )
    
    with col3:
        render_feature_highlight(
            title="View Profile",
            description="Manage your account settings",
            icon="👤",
            button_text="Edit Profile",
            button_callback=lambda: setattr(st.session_state, 'current_page', 'My Profile')
        )


def render_activity_section():
    """Render recent activity section"""
    user = st.session_state.user
    
    # Mock activity data (in real app, this would come from database)
    activities = [
        {
            'icon': '📝',
            'title': 'Book Created',
            'description': 'Started working on a new book',
            'timestamp': '2024-01-15T10:30:00'
        },
        {
            'icon': '💾',
            'title': 'Chapter Saved',
            'description': 'Saved Chapter 3: "Advanced Concepts"',
            'timestamp': '2024-01-14T15:45:00'
        },
        {
            'icon': '🎯',
            'title': 'Goal Reached',
            'description': 'Completed 1000 words today!',
            'timestamp': '2024-01-13T18:20:00'
        }
    ]
    
    render_activity_feed(activities)


def render_tips_section():
    """Render writing tips section"""
    st.markdown("### 💡 Writing Tips")
    
    tips = [
        "Set a daily word count goal to maintain momentum",
        "Use AI assistance to overcome writer's block",
        "Break your book into smaller, manageable chapters",
        "Review and edit regularly for better quality",
        "Consider your target audience when writing"
    ]
    
    for tip in tips:
        st.markdown(f"• {tip}")
    
    st.markdown("---")
    
    # Daily writing goal tracker
    st.markdown("### 🎯 Daily Writing Goal")
    
    goal = st.number_input("Set your daily word goal:", min_value=100, max_value=5000, value=500, step=100)
    
    # Mock progress (in real app, track actual writing)
    progress = 350  # words written today
    progress_percentage = min(progress / goal, 1.0)
    
    st.progress(progress_percentage)
    st.markdown(f"Progress: {progress}/{goal} words ({progress_percentage*100:.1f}%)")


def publish_book(book_id: int):
    """Publish a book"""
    db = get_db()
    
    success = db.books.update_book(book_id, status='published')
    
    if success:
        st.success("Book published successfully!")
        st.rerun()
    else:
        st.error("Failed to publish book. Please try again.")
