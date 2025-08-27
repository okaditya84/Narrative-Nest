"""
Marketplace page for browsing and purchasing books
"""
import streamlit as st
from typing import Dict, List, Optional
from database.database import get_db
from ui.styles import MARKETPLACE_CSS
from ui.components import (
    render_header, render_book_card, render_search_filter_section,
    render_pagination, render_empty_state, render_success_message, render_error_message
)
from utils.helpers import format_currency, paginate_list


def render_marketplace():
    """Render marketplace page"""
    st.markdown(MARKETPLACE_CSS, unsafe_allow_html=True)
    
    # Page header
    render_header(
        title="📚 Book Marketplace",
        subtitle="Discover amazing books created by talented authors"
    )
    
    # Search and filters
    filters = render_search_filter_section()
    
    # Get and display books
    books = get_marketplace_books(filters)
    render_books_grid(books, filters)


def get_marketplace_books(filters: Dict) -> List[Dict]:
    """Get books from marketplace with filters applied"""
    db = get_db()
    
    # Get all marketplace books
    all_books = db.books.get_marketplace_books(limit=100)
    
    # Apply search filter
    if filters['search_query']:
        search_query = filters['search_query'].lower()
        all_books = [
            book for book in all_books
            if search_query in book.get('title', '').lower() or
               search_query in book.get('description', '').lower() or
               search_query in book.get('author_name', '').lower()
        ]
    
    # Apply genre filter
    if filters['genre_filter'] != "All Genres":
        all_books = [
            book for book in all_books
            if book.get('genre') == filters['genre_filter']
        ]
    
    # Apply sorting
    if filters['sort_by'] == "Newest":
        all_books.sort(key=lambda x: x.get('created_at', ''), reverse=True)
    elif filters['sort_by'] == "Oldest":
        all_books.sort(key=lambda x: x.get('created_at', ''))
    elif filters['sort_by'] == "Rating":
        all_books.sort(key=lambda x: x.get('rating', 0), reverse=True)
    elif filters['sort_by'] == "Price: Low to High":
        all_books.sort(key=lambda x: x.get('price', 0))
    elif filters['sort_by'] == "Price: High to Low":
        all_books.sort(key=lambda x: x.get('price', 0), reverse=True)
    elif filters['sort_by'] == "Title A-Z":
        all_books.sort(key=lambda x: x.get('title', '').lower())
    
    return all_books


def render_books_grid(books: List[Dict], filters: Dict):
    """Render books in a grid layout"""
    if not books:
        render_empty_state(
            title="No Books Found",
            description="Try adjusting your search criteria or filters",
            icon="🔍"
        )
        return
    
    # Pagination
    page = st.session_state.get('marketplace_page', 1)
    per_page = 12
    
    paginated = paginate_list(books, page, per_page)
    
    # Display results info
    total_books = len(books)
    start_index = (page - 1) * per_page + 1
    end_index = min(page * per_page, total_books)
    
    st.markdown(f"**Showing {start_index}-{end_index} of {total_books} books**")
    
    # Books grid
    st.markdown('<div class="books-grid">', unsafe_allow_html=True)
    
    # Display books in rows of 3
    book_items = paginated['items']
    for i in range(0, len(book_items), 3):
        cols = st.columns(3)
        
        for j, col in enumerate(cols):
            if i + j < len(book_items):
                book = book_items[i + j]
                with col:
                    render_marketplace_book_card(book)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Pagination controls
    if paginated['total_pages'] > 1:
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            if st.button("⏪ Previous", disabled=not paginated['has_prev']):
                st.session_state.marketplace_page = paginated['prev_page']
                st.rerun()
        
        with col2:
            st.markdown(f"<div style='text-align: center; padding: 8px;'>Page {paginated['page']} of {paginated['total_pages']}</div>", unsafe_allow_html=True)
        
        with col3:
            if st.button("Next ⏩", disabled=not paginated['has_next']):
                st.session_state.marketplace_page = paginated['next_page']
                st.rerun()


def render_marketplace_book_card(book: Dict):
    """Render a book card for marketplace"""
    st.markdown('<div class="marketplace-book-card">', unsafe_allow_html=True)
    
    # Book badge (free/paid)
    if book.get('price', 0) == 0:
        st.markdown('<div class="book-badge free">FREE</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="book-badge">PREMIUM</div>', unsafe_allow_html=True)
    
    # Book cover
    st.markdown(f"""
    <div class="book-cover" style="height: 150px; margin-bottom: 15px;">
        📖 {book.get('title', 'Untitled')[:15]}...
    </div>
    """, unsafe_allow_html=True)
    
    # Book details
    st.markdown(f'<div class="book-title">{book.get("title", "Untitled")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="book-author">by {book.get("author_name", "Unknown Author")}</div>', unsafe_allow_html=True)
    
    # Description
    description = book.get('description', 'No description available.')
    if len(description) > 80:
        description = description[:80] + "..."
    st.markdown(f'<div class="book-description">{description}</div>', unsafe_allow_html=True)
    
    # Rating
    rating = book.get('rating', 0)
    total_reviews = book.get('total_reviews', 0)
    if rating > 0:
        stars = "⭐" * int(rating)
        st.markdown(f'<div class="book-rating">{stars} <span class="rating-value">({total_reviews})</span></div>', unsafe_allow_html=True)
    
    # Price
    price = book.get('price', 0)
    if price > 0:
        st.markdown(f'<div class="book-price">{format_currency(price)}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="book-price" style="color: #2196F3;">FREE</div>', unsafe_allow_html=True)
    
    # Metadata
    col1, col2 = st.columns(2)
    with col1:
        if book.get('word_count'):
            st.markdown(f"📚 {book['word_count']} words")
    with col2:
        if book.get('chapter_count'):
            st.markdown(f"📝 {book['chapter_count']} chapters")
    
    # Action buttons
    st.markdown('<div class="book-actions">', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("👁️ Preview", key=f"preview_{book['book_id']}", help="Preview this book"):
            show_book_preview(book)
    
    with col2:
        user = st.session_state.get('user')
        if user:
            # Check if user already owns this book
            if has_user_purchased_book(user['user_id'], book['book_id']):
                if st.button("📖 Read", key=f"read_{book['book_id']}", help="You own this book"):
                    read_book(book)
            else:
                if price > 0:
                    if st.button("💳 Buy", key=f"buy_{book['book_id']}", help=f"Purchase for {format_currency(price)}"):
                        purchase_book(book)
                else:
                    if st.button("⬇️ Download", key=f"download_{book['book_id']}", help="Download free book"):
                        download_free_book(book)
        else:
            st.markdown('<div style="text-align: center; color: #666; font-size: 0.9rem;">Sign in to purchase</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


def show_book_preview(book: Dict):
    """Show book preview in a modal-like interface"""
    st.session_state.preview_book = book
    
    with st.expander(f"📖 Preview: {book['title']}", expanded=True):
        st.markdown(f"**Author:** {book.get('author_name', 'Unknown')}")
        st.markdown(f"**Genre:** {book.get('genre', 'Unknown')}")
        st.markdown(f"**Description:** {book.get('description', 'No description available.')}")
        
        if book.get('word_count'):
            st.markdown(f"**Word Count:** {book['word_count']:,} words")
        
        if book.get('rating', 0) > 0:
            st.markdown(f"**Rating:** {'⭐' * int(book['rating'])} ({book.get('total_reviews', 0)} reviews)")
        
        # Show first chapter if available
        db = get_db()
        chapters = db.chapters.get_book_chapters(book['book_id'])
        
        if chapters:
            first_chapter = chapters[0]
            st.markdown("### Sample Chapter")
            st.markdown(f"**{first_chapter['title']}**")
            
            # Show first 300 words
            content = first_chapter.get('content', '')
            words = content.split()
            if len(words) > 300:
                preview_content = ' '.join(words[:300]) + "..."
            else:
                preview_content = content
            
            st.markdown(preview_content)
            
            if len(words) > 300:
                st.markdown("*Preview continues... Purchase to read the full book.*")


def has_user_purchased_book(user_id: int, book_id: int) -> bool:
    """Check if user has purchased the book"""
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT COUNT(*) FROM book_purchases 
        WHERE user_id = ? AND book_id = ?
    ''', (user_id, book_id))
    
    count = cursor.fetchone()[0]
    conn.close()
    
    return count > 0


def purchase_book(book: Dict):
    """Handle book purchase"""
    user = st.session_state.user
    price = book.get('price', 0)
    
    # In a real app, this would integrate with a payment processor
    # For now, we'll simulate the purchase
    
    st.info(f"💳 Processing purchase of '{book['title']}' for {format_currency(price)}...")
    
    # Simulate payment processing
    if simulate_payment(user['user_id'], book['book_id'], price):
        render_success_message(f"Successfully purchased '{book['title']}'! You can now read it anytime.")
        
        # Update user's purchase count
        db = get_db()
        current_count = user.get('total_books_purchased', 0)
        db.users.update_user(user['user_id'], total_books_purchased=current_count + 1)
        
        # Refresh user data
        updated_user = db.users.get_user_by_id(user['user_id'])
        if updated_user:
            st.session_state.user = updated_user
        
        st.rerun()
    else:
        render_error_message("Payment failed. Please try again.")


def download_free_book(book: Dict):
    """Handle free book download"""
    user = st.session_state.user
    
    # Record the "purchase" for free books
    if simulate_payment(user['user_id'], book['book_id'], 0.0):
        render_success_message(f"Successfully downloaded '{book['title']}'! You can now read it anytime.")
        
        # Update user's purchase count
        db = get_db()
        current_count = user.get('total_books_purchased', 0)
        db.users.update_user(user['user_id'], total_books_purchased=current_count + 1)
        
        st.rerun()
    else:
        render_error_message("Download failed. Please try again.")


def read_book(book: Dict):
    """Open book for reading"""
    st.session_state.reading_book = book
    st.session_state.current_page = "Read Book"
    st.rerun()


def simulate_payment(user_id: int, book_id: int, amount: float) -> bool:
    """Simulate payment processing"""
    try:
        db = get_db()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Record purchase
        cursor.execute('''
            INSERT INTO book_purchases (user_id, book_id, amount_paid, payment_method, transaction_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, book_id, amount, 'simulation', f'sim_{user_id}_{book_id}'))
        
        # Update book sales count
        cursor.execute('''
            UPDATE books 
            SET total_sales = total_sales + 1 
            WHERE book_id = ?
        ''', (book_id,))
        
        conn.commit()
        conn.close()
        
        return True
    except Exception as e:
        print(f"Purchase simulation failed: {e}")
        return False
