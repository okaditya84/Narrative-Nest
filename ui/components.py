"""
Reusable UI components for the AI E-book Generator
"""
import streamlit as st
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
from utils.helpers import format_datetime, calculate_reading_time, format_currency


def render_header(title: str, subtitle: str = None):
    """Render the main header"""
    st.markdown(f"""
    <div class="main-header">
        <h1>{title}</h1>
        {f'<p>{subtitle}</p>' if subtitle else ''}
    </div>
    """, unsafe_allow_html=True)


def render_card(title: str, content: str = None, header_content: Any = None):
    """Render a styled card"""
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        
        if title:
            st.markdown(f'<div class="card-header"><h3 class="card-title">{title}</h3></div>', unsafe_allow_html=True)
        
        if header_content:
            header_content()
        
        if content:
            st.markdown(content)
        
        st.markdown('</div>', unsafe_allow_html=True)


def render_success_message(message: str):
    """Render success message"""
    st.markdown(f'<div class="success-message">✅ {message}</div>', unsafe_allow_html=True)


def render_error_message(message: str):
    """Render error message"""
    st.markdown(f'<div class="error-message">❌ {message}</div>', unsafe_allow_html=True)


def render_warning_message(message: str):
    """Render warning message"""
    st.markdown(f'<div class="warning-message">⚠️ {message}</div>', unsafe_allow_html=True)


def render_info_message(message: str):
    """Render info message"""
    st.markdown(f'<div class="info-message">ℹ️ {message}</div>', unsafe_allow_html=True)


def render_loading_spinner(message: str = "Loading..."):
    """Render loading spinner"""
    st.markdown(f"""
    <div style="text-align: center; margin: 20px 0;">
        <div class="loading-spinner"></div>
        <p>{message}</p>
    </div>
    """, unsafe_allow_html=True)


def render_metric_card(title: str, value: str, delta: str = None, delta_color: str = "normal"):
    """Render a metric card"""
    delta_html = ""
    if delta:
        color = "#4CAF50" if delta_color == "normal" else "#f44336" if delta_color == "inverse" else "#666"
        delta_html = f'<div style="color: {color}; font-size: 0.9rem; margin-top: 5px;">{delta}</div>'
    
    st.markdown(f"""
    <div class="metric-card">
        <div style="font-size: 2rem; font-weight: 700; color: #667eea; margin-bottom: 5px;">{value}</div>
        <div style="font-size: 1rem; color: #666;">{title}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


def render_book_card(book: Dict, show_actions: bool = True, action_callback: Callable = None):
    """Render a book card"""
    st.markdown('<div class="book-card">', unsafe_allow_html=True)
    
    # Book cover placeholder
    st.markdown(f"""
    <div class="book-cover">
        📖 {book.get('title', 'Untitled')[:20]}...
    </div>
    """, unsafe_allow_html=True)
    
    # Book details
    st.markdown(f'<div class="book-title">{book.get("title", "Untitled")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="book-author">by {book.get("author_name", "Unknown Author")}</div>', unsafe_allow_html=True)
    
    description = book.get('description', 'No description available.')
    if len(description) > 100:
        description = description[:100] + "..."
    st.markdown(f'<div class="book-description">{description}</div>', unsafe_allow_html=True)
    
    # Book metadata
    col1, col2 = st.columns(2)
    with col1:
        if book.get('word_count'):
            reading_time = calculate_reading_time(book['word_count'])
            st.markdown(f"📚 {reading_time}")
        if book.get('chapter_count'):
            st.markdown(f"📝 {book['chapter_count']} chapters")
    
    with col2:
        if book.get('rating'):
            stars = "⭐" * int(book['rating'])
            st.markdown(f"{stars} ({book.get('total_reviews', 0)})")
        if book.get('price'):
            st.markdown(f"💰 {format_currency(book['price'])}")
    
    # Actions
    if show_actions and action_callback:
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("View", key=f"view_{book.get('book_id', 'unknown')}"):
                action_callback('view', book)
        with col2:
            if book.get('price', 0) > 0:
                if st.button("Buy", key=f"buy_{book.get('book_id', 'unknown')}"):
                    action_callback('buy', book)
            else:
                if st.button("Download", key=f"download_{book.get('book_id', 'unknown')}"):
                    action_callback('download', book)
        with col3:
            if st.button("♡", key=f"favorite_{book.get('book_id', 'unknown')}"):
                action_callback('favorite', book)
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_chapter_editor(chapter: Dict, on_save: Callable = None, on_delete: Callable = None):
    """Render chapter editor"""
    st.markdown('<div class="chapter-editor">', unsafe_allow_html=True)
    
    # Chapter header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f'<h4>Chapter {chapter.get("chapter_number", "N/A")}: {chapter.get("title", "Untitled")}</h4>', unsafe_allow_html=True)
    with col2:
        if on_delete and st.button("🗑️ Delete", key=f"delete_chapter_{chapter.get('chapter_id')}"):
            on_delete(chapter)
    
    # Chapter content editor
    content = st.text_area(
        "Content",
        value=chapter.get('content', ''),
        height=300,
        key=f"content_{chapter.get('chapter_id', 'new')}"
    )
    
    # Save button
    if on_save:
        if st.button("💾 Save Chapter", key=f"save_chapter_{chapter.get('chapter_id', 'new')}"):
            chapter['content'] = content
            on_save(chapter)
    
    # Chapter stats
    if content:
        word_count = len(content.split())
        reading_time = calculate_reading_time(word_count)
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Words:** {word_count}")
        with col2:
            st.markdown(f"**Reading time:** {reading_time}")
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_progress_bar(current: int, total: int, label: str = "Progress"):
    """Render a progress bar"""
    if total > 0:
        progress = current / total
        st.progress(progress)
        st.markdown(f"{label}: {current}/{total} ({progress*100:.1f}%)")
    else:
        st.progress(0)
        st.markdown(f"{label}: 0/0 (0%)")


def render_rating_stars(rating: float, max_rating: int = 5, size: str = "medium"):
    """Render rating stars"""
    sizes = {
        "small": "1rem",
        "medium": "1.2rem",
        "large": "1.5rem"
    }
    font_size = sizes.get(size, "1.2rem")
    
    full_stars = int(rating)
    half_star = rating - full_stars >= 0.5
    empty_stars = max_rating - full_stars - (1 if half_star else 0)
    
    stars_html = "⭐" * full_stars
    if half_star:
        stars_html += "⭐"  # You could use a half-star emoji if available
    stars_html += "☆" * empty_stars
    
    st.markdown(f'<span style="font-size: {font_size}; color: #ffd700;">{stars_html}</span>', unsafe_allow_html=True)


def render_search_filter_section():
    """Render search and filter section"""
    st.markdown('<div class="search-filter-section">', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        search_query = st.text_input("🔍 Search books...", placeholder="Enter title, author, or keywords")
    
    with col2:
        genre_filter = st.selectbox(
            "Genre",
            ["All Genres", "Fiction", "Non-Fiction", "Mystery", "Romance", "Science Fiction", 
             "Fantasy", "Thriller", "Biography", "Self-Help", "Business", "Technology"]
        )
    
    with col3:
        sort_by = st.selectbox(
            "Sort by",
            ["Newest", "Oldest", "Rating", "Price: Low to High", "Price: High to Low", "Title A-Z"]
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    return {
        'search_query': search_query,
        'genre_filter': genre_filter,
        'sort_by': sort_by
    }


def render_pagination(current_page: int, total_pages: int, on_page_change: Callable):
    """Render pagination controls"""
    if total_pages <= 1:
        return current_page
    
    st.markdown('<div class="pagination">', unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns([1, 1, 2, 1, 1])
    
    with col1:
        if st.button("⏮️ First", disabled=current_page == 1):
            on_page_change(1)
    
    with col2:
        if st.button("⏪ Prev", disabled=current_page == 1):
            on_page_change(current_page - 1)
    
    with col3:
        st.markdown(f"<div style='text-align: center; padding: 8px;'>Page {current_page} of {total_pages}</div>", unsafe_allow_html=True)
    
    with col4:
        if st.button("Next ⏩", disabled=current_page == total_pages):
            on_page_change(current_page + 1)
    
    with col5:
        if st.button("Last ⏭️", disabled=current_page == total_pages):
            on_page_change(total_pages)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    return current_page


def render_user_avatar(username: str, size: int = 40):
    """Render user avatar"""
    # Generate a simple avatar based on username
    avatar_color = f"hsl({hash(username) % 360}, 70%, 60%)"
    initials = username[:2].upper() if username else "??"
    
    st.markdown(f"""
    <div style="
        width: {size}px;
        height: {size}px;
        border-radius: 50%;
        background: {avatar_color};
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-weight: 600;
        font-size: {size // 2}px;
        margin: 0 auto;
    ">
        {initials}
    </div>
    """, unsafe_allow_html=True)


def render_confirmation_dialog(message: str, confirm_text: str = "Confirm", cancel_text: str = "Cancel"):
    """Render confirmation dialog"""
    st.warning(message)
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button(confirm_text, type="primary"):
            return True
    with col2:
        if st.button(cancel_text):
            return False
    
    return None


def render_empty_state(title: str, description: str, icon: str = "📭", action_text: str = None, action_callback: Callable = None):
    """Render empty state"""
    st.markdown(f"""
    <div style="text-align: center; padding: 60px 20px; color: #666;">
        <div style="font-size: 4rem; margin-bottom: 20px;">{icon}</div>
        <h3 style="color: #333; margin-bottom: 10px;">{title}</h3>
        <p style="font-size: 1.1rem; margin-bottom: 30px;">{description}</p>
    </div>
    """, unsafe_allow_html=True)
    
    if action_text and action_callback:
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button(action_text, type="primary"):
                action_callback()


def render_feature_highlight(title: str, description: str, icon: str, button_text: str = None, button_callback: Callable = None):
    """Render feature highlight card"""
    st.markdown(f"""
    <div style="
        background: linear-gradient(45deg, rgba(102, 126, 234, 0.1), rgba(118, 75, 162, 0.1));
        border-radius: 15px;
        padding: 30px;
        text-align: center;
        border: 1px solid rgba(102, 126, 234, 0.2);
        margin: 20px 0;
    ">
        <div style="font-size: 3rem; margin-bottom: 15px;">{icon}</div>
        <h3 style="color: #333; margin-bottom: 15px;">{title}</h3>
        <p style="color: #666; font-size: 1.1rem; margin-bottom: 20px;">{description}</p>
    </div>
    """, unsafe_allow_html=True)
    
    if button_text and button_callback:
        if st.button(button_text, type="primary", key=f"feature_{title.replace(' ', '_')}"):
            button_callback()


def render_stats_dashboard(stats: Dict[str, Any]):
    """Render statistics dashboard"""
    st.markdown('<div class="dashboard-stats">', unsafe_allow_html=True)
    
    cols = st.columns(len(stats))
    
    for i, (key, value) in enumerate(stats.items()):
        with cols[i]:
            if isinstance(value, dict):
                render_metric_card(
                    title=value.get('title', key),
                    value=str(value.get('value', 0)),
                    delta=value.get('delta'),
                    delta_color=value.get('delta_color', 'normal')
                )
            else:
                render_metric_card(title=key.replace('_', ' ').title(), value=str(value))
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_activity_feed(activities: List[Dict]):
    """Render activity feed"""
    st.markdown('<div class="recent-activity">', unsafe_allow_html=True)
    st.markdown('<h3 style="margin-bottom: 20px;">Recent Activity</h3>', unsafe_allow_html=True)
    
    if not activities:
        render_empty_state(
            title="No Recent Activity",
            description="Your activity will appear here as you use the platform.",
            icon="📝"
        )
    else:
        for activity in activities:
            icon = activity.get('icon', '📝')
            title = activity.get('title', 'Unknown Activity')
            description = activity.get('description', '')
            timestamp = activity.get('timestamp', datetime.now())
            
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            
            time_str = format_datetime(timestamp, 'readable')
            
            st.markdown(f"""
            <div class="activity-item">
                <div class="activity-icon">{icon}</div>
                <div class="activity-content">
                    <div class="activity-title">{title}</div>
                    <div class="activity-description">{description}</div>
                </div>
                <div class="activity-time">{time_str}</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
