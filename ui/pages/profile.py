"""
User profile page for account management
"""
import streamlit as st
from typing import Dict, Optional
from database.database import get_db
from auth.authentication import get_auth_manager
from ui.components import (
    render_header, render_card, render_success_message, render_error_message,
    render_user_avatar, render_stats_dashboard
)
from utils.validators import validate_email, validate_username, validate_password
from utils.helpers import format_datetime, calculate_reading_time


def render_profile():
    """Render user profile page"""
    user = st.session_state.user
    
    render_header(
        title="👤 My Profile",
        subtitle="Manage your account and view your activity"
    )
    
    # Profile tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📝 Profile Info", "🔐 Security", "📊 Stats", "📚 My Books"])
    
    with tab1:
        render_profile_info(user)
    
    with tab2:
        render_security_settings(user)
    
    with tab3:
        render_user_stats(user)
    
    with tab4:
        render_user_books(user)


def render_profile_info(user: Dict):
    """Render profile information section"""
    st.markdown("### 📝 Profile Information")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        # User avatar
        render_user_avatar(user['username'], size=120)
        
        st.markdown(f"**Member since:** {format_datetime(user.get('created_at', ''), 'short')}")
        
        if user.get('is_verified'):
            st.markdown("✅ **Verified Account**")
        else:
            st.markdown("⚠️ **Unverified Account**")
            if st.button("Send Verification Email"):
                send_verification_email(user['email'])
    
    with col2:
        # Editable profile form
        with st.form("profile_form"):
            col_a, col_b = st.columns(2)
            
            with col_a:
                username = st.text_input("Username", value=user['username'])
                email = st.text_input("Email", value=user['email'])
            
            with col_b:
                full_name = st.text_input("Full Name", value=user.get('full_name', '') or '')
                # Profile image upload placeholder
                st.file_uploader("Profile Image", type=['jpg', 'jpeg', 'png'], help="Feature coming soon")
            
            bio = st.text_area(
                "Bio", 
                value=user.get('bio', '') or '',
                height=100,
                placeholder="Tell us about yourself, your writing interests, etc."
            )
            
            # User preferences
            st.markdown("**Preferences**")
            
            # Parse existing preferences
            preferences = user.get('preferences', '{}')
            if isinstance(preferences, str):
                try:
                    import json
                    preferences = json.loads(preferences)
                except:
                    preferences = {}
            
            col_i, col_ii = st.columns(2)
            with col_i:
                email_notifications = st.checkbox(
                    "Email Notifications", 
                    value=preferences.get('email_notifications', True)
                )
                marketing_emails = st.checkbox(
                    "Marketing Emails", 
                    value=preferences.get('marketing_emails', False)
                )
            
            with col_ii:
                default_genre = st.selectbox(
                    "Preferred Genre",
                    ["Fiction", "Non-Fiction", "Mystery", "Romance", "Science Fiction", "Fantasy", "Business"],
                    index=0 if not preferences.get('default_genre') else 
                    ["Fiction", "Non-Fiction", "Mystery", "Romance", "Science Fiction", "Fantasy", "Business"].index(preferences.get('default_genre')) 
                    if preferences.get('default_genre') in ["Fiction", "Non-Fiction", "Mystery", "Romance", "Science Fiction", "Fantasy", "Business"] else 0
                )
                
                writing_goal = st.number_input(
                    "Daily Writing Goal (words)",
                    min_value=100,
                    max_value=5000,
                    value=preferences.get('daily_writing_goal', 500),
                    step=100
                )
            
            submit_button = st.form_submit_button("💾 Save Profile", type="primary")
            
            if submit_button:
                update_profile(user['user_id'], {
                    'username': username,
                    'email': email,
                    'full_name': full_name,
                    'bio': bio,
                    'preferences': {
                        'email_notifications': email_notifications,
                        'marketing_emails': marketing_emails,
                        'default_genre': default_genre,
                        'daily_writing_goal': writing_goal
                    }
                })


def render_security_settings(user: Dict):
    """Render security settings section"""
    st.markdown("### 🔐 Security Settings")
    
    # Change password
    st.markdown("#### Change Password")
    
    with st.form("password_form"):
        current_password = st.text_input("Current Password", type="password")
        new_password = st.text_input("New Password", type="password")
        confirm_password = st.text_input("Confirm New Password", type="password")
        
        if st.form_submit_button("🔒 Change Password"):
            change_password(user['user_id'], current_password, new_password, confirm_password)
    
    st.markdown("---")
    
    # Account actions
    st.markdown("#### Account Actions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📧 Change Email"):
            st.info("Email change feature coming soon")
        
        if st.button("🔄 Refresh Session"):
            refresh_session()
    
    with col2:
        if st.button("⚠️ Deactivate Account", help="Temporarily disable your account"):
            if st.checkbox("I understand this will deactivate my account"):
                if st.button("Confirm Deactivation"):
                    deactivate_account(user['user_id'])
        
        if st.button("🗑️ Delete Account", help="Permanently delete your account"):
            render_delete_account_confirmation()


def render_user_stats(user: Dict):
    """Render user statistics"""
    st.markdown("### 📊 Your Statistics")
    
    db = get_db()
    
    # Get user's books
    user_books = db.books.get_user_books(user['user_id'])
    
    # Calculate comprehensive stats
    total_books = len(user_books)
    published_books = len([book for book in user_books if book.get('status') == 'published'])
    draft_books = len([book for book in user_books if book.get('status') == 'draft'])
    books_for_sale = len([book for book in user_books if book.get('status') == 'for_sale'])
    
    total_words = sum(book.get('word_count', 0) for book in user_books)
    total_chapters = sum(book.get('chapter_count', 0) for book in user_books)
    
    # Reading time calculation
    total_reading_time = calculate_reading_time(total_words)
    
    # Revenue calculation (mock)
    total_revenue = sum(book.get('price', 0) * book.get('total_sales', 0) for book in user_books)
    
    stats = {
        "Total Books": {
            "value": total_books,
            "title": "Books Created"
        },
        "Published": {
            "value": published_books,
            "title": "Published Books"
        },
        "Drafts": {
            "value": draft_books,
            "title": "Draft Books"
        },
        "For Sale": {
            "value": books_for_sale,
            "title": "Books for Sale"
        },
        "Words Written": {
            "value": f"{total_words:,}",
            "title": "Total Words"
        },
        "Chapters": {
            "value": total_chapters,
            "title": "Total Chapters"
        },
        "Reading Time": {
            "value": total_reading_time,
            "title": "Content Created"
        },
        "Revenue": {
            "value": f"${total_revenue:.2f}",
            "title": "Total Earnings"
        }
    }
    
    render_stats_dashboard(stats)
    
    # Writing progress chart (placeholder)
    st.markdown("#### 📈 Writing Progress")
    st.info("Writing progress charts coming soon!")
    
    # Achievement badges
    st.markdown("#### 🏆 Achievements")
    
    achievements = get_user_achievements(user, total_words, total_books)
    
    if achievements:
        cols = st.columns(len(achievements))
        for i, achievement in enumerate(achievements):
            with cols[i]:
                st.markdown(f"""
                <div style="
                    text-align: center;
                    padding: 20px;
                    background: linear-gradient(45deg, rgba(102, 126, 234, 0.1), rgba(118, 75, 162, 0.1));
                    border-radius: 10px;
                    margin: 10px 0;
                ">
                    <div style="font-size: 2rem; margin-bottom: 10px;">{achievement['icon']}</div>
                    <div style="font-weight: 600; color: #333;">{achievement['title']}</div>
                    <div style="font-size: 0.9rem; color: #666;">{achievement['description']}</div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.markdown("Keep writing to unlock achievements! 🎯")


def render_user_books(user: Dict):
    """Render user's books section"""
    st.markdown("### 📚 My Books")
    
    db = get_db()
    user_books = db.books.get_user_books(user['user_id'])
    
    if not user_books:
        st.info("You haven't created any books yet. Start your writing journey!")
        if st.button("🚀 Create Your First Book"):
            st.session_state.current_page = "Create Book"
            st.rerun()
        return
    
    # Filter and sort options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.selectbox("Filter by Status", ["All", "Draft", "Published", "For Sale"])
    
    with col2:
        sort_by = st.selectbox("Sort by", ["Newest", "Oldest", "Title A-Z", "Word Count"])
    
    with col3:
        view_mode = st.selectbox("View", ["Grid", "List"])
    
    # Apply filters
    filtered_books = user_books
    
    if status_filter != "All":
        status_map = {"Draft": "draft", "Published": "published", "For Sale": "for_sale"}
        filtered_books = [book for book in filtered_books if book.get('status') == status_map[status_filter]]
    
    # Apply sorting
    if sort_by == "Newest":
        filtered_books.sort(key=lambda x: x.get('created_at', ''), reverse=True)
    elif sort_by == "Oldest":
        filtered_books.sort(key=lambda x: x.get('created_at', ''))
    elif sort_by == "Title A-Z":
        filtered_books.sort(key=lambda x: x.get('title', '').lower())
    elif sort_by == "Word Count":
        filtered_books.sort(key=lambda x: x.get('word_count', 0), reverse=True)
    
    # Display books
    if view_mode == "Grid":
        render_books_grid_view(filtered_books)
    else:
        render_books_list_view(filtered_books)


def render_books_grid_view(books):
    """Render books in grid view"""
    for i in range(0, len(books), 3):
        cols = st.columns(3)
        
        for j, col in enumerate(cols):
            if i + j < len(books):
                book = books[i + j]
                with col:
                    render_user_book_card(book)


def render_books_list_view(books):
    """Render books in list view"""
    for book in books:
        with st.container():
            col1, col2, col3 = st.columns([1, 3, 1])
            
            with col1:
                # Book cover thumbnail
                st.markdown(f"""
                <div style="
                    width: 60px;
                    height: 80px;
                    background: linear-gradient(45deg, #667eea, #764ba2);
                    border-radius: 5px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    color: white;
                    font-size: 20px;
                    margin: 10px 0;
                ">
                    📖
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"**{book['title']}**")
                st.markdown(f"Status: {book.get('status', 'draft').title()}")
                st.markdown(f"Words: {book.get('word_count', 0):,} | Chapters: {book.get('chapter_count', 0)}")
                st.markdown(f"Updated: {format_datetime(book.get('updated_at', ''), 'readable')}")
            
            with col3:
                if st.button("✏️ Edit", key=f"edit_{book['book_id']}"):
                    st.session_state.editing_book_id = book['book_id']
                    st.session_state.current_page = "Create Book"
                    st.rerun()
                
                if st.button("🗑️ Delete", key=f"delete_{book['book_id']}"):
                    delete_book(book['book_id'])
            
            st.markdown("---")


def render_user_book_card(book: Dict):
    """Render a user's book card"""
    st.markdown(f"""
    <div style="
        background: white;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
        margin: 10px 0;
        border: 1px solid rgba(0, 0, 0, 0.1);
    ">
        <div style="
            width: 100%;
            height: 120px;
            background: linear-gradient(45deg, #667eea, #764ba2);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 24px;
            margin-bottom: 15px;
        ">
            📖
        </div>
        
        <h4 style="margin: 10px 0; color: #333;">{book.get('title', 'Untitled')}</h4>
        <p style="color: #666; font-size: 0.9rem; margin: 5px 0;">
            Status: {book.get('status', 'draft').title()}
        </p>
        <p style="color: #666; font-size: 0.9rem; margin: 5px 0;">
            {book.get('word_count', 0):,} words • {book.get('chapter_count', 0)} chapters
        </p>
        <p style="color: #999; font-size: 0.8rem;">
            Updated: {format_datetime(book.get('updated_at', ''), 'short')}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✏️ Edit", key=f"edit_card_{book['book_id']}"):
            st.session_state.editing_book_id = book['book_id']
            st.session_state.current_page = "Create Book"
            st.rerun()
    
    with col2:
        if st.button("🗑️ Delete", key=f"delete_card_{book['book_id']}"):
            delete_book(book['book_id'])


def update_profile(user_id: int, data: Dict):
    """Update user profile"""
    auth_manager = get_auth_manager()
    
    # Validate data
    if 'email' in data and data['email']:
        email_valid, email_msg = validate_email(data['email'])
        if not email_valid:
            render_error_message(email_msg)
            return
    
    if 'username' in data and data['username']:
        username_valid, username_msg = validate_username(data['username'])
        if not username_valid:
            render_error_message(username_msg)
            return
    
    # Convert preferences to JSON string
    if 'preferences' in data:
        import json
        data['preferences'] = json.dumps(data['preferences'])
    
    # Update profile
    success, message = auth_manager.update_user_profile(user_id, **data)
    
    if success:
        render_success_message("Profile updated successfully!")
        
        # Refresh user data in session
        db = get_db()
        updated_user = db.users.get_user_by_id(user_id)
        if updated_user:
            st.session_state.user = updated_user
        
        st.rerun()
    else:
        render_error_message(message)


def change_password(user_id: int, current_password: str, new_password: str, confirm_password: str):
    """Change user password"""
    # Validate inputs
    if not current_password or not new_password or not confirm_password:
        render_error_message("Please fill in all password fields")
        return
    
    if new_password != confirm_password:
        render_error_message("New passwords do not match")
        return
    
    # Validate new password strength
    password_valid, password_msg = validate_password(new_password)
    if not password_valid:
        render_error_message(password_msg)
        return
    
    # Change password
    auth_manager = get_auth_manager()
    success, message = auth_manager.change_password(user_id, current_password, new_password)
    
    if success:
        render_success_message("Password changed successfully!")
    else:
        render_error_message(message)


def get_user_achievements(user: Dict, total_words: int, total_books: int) -> list:
    """Get user achievements based on their activity"""
    achievements = []
    
    # Word count achievements
    if total_words >= 1000:
        achievements.append({
            'icon': '📝',
            'title': 'First 1K Words',
            'description': 'Wrote your first 1,000 words'
        })
    
    if total_words >= 10000:
        achievements.append({
            'icon': '✍️',
            'title': 'Prolific Writer',
            'description': 'Wrote over 10,000 words'
        })
    
    if total_words >= 50000:
        achievements.append({
            'icon': '🏆',
            'title': 'Novel Length',
            'description': 'Wrote a novel-length work'
        })
    
    # Book count achievements
    if total_books >= 1:
        achievements.append({
            'icon': '📚',
            'title': 'Author',
            'description': 'Created your first book'
        })
    
    if total_books >= 5:
        achievements.append({
            'icon': '🌟',
            'title': 'Seasoned Author',
            'description': 'Created 5 books'
        })
    
    # Time-based achievements
    import datetime
    member_since = datetime.datetime.fromisoformat(user.get('created_at', '').replace('Z', '+00:00'))
    days_since = (datetime.datetime.now() - member_since).days
    
    if days_since >= 30:
        achievements.append({
            'icon': '📅',
            'title': 'One Month Strong',
            'description': 'Member for over 30 days'
        })
    
    return achievements


def delete_book(book_id: int):
    """Delete a book"""
    if st.checkbox(f"I confirm I want to delete this book", key=f"confirm_delete_{book_id}"):
        if st.button("Permanently Delete", key=f"final_delete_{book_id}", type="primary"):
            db = get_db()
            conn = db.get_connection()
            cursor = conn.cursor()
            
            try:
                # Delete chapters first
                cursor.execute('DELETE FROM chapters WHERE book_id = ?', (book_id,))
                
                # Delete book
                cursor.execute('DELETE FROM books WHERE book_id = ?', (book_id,))
                
                conn.commit()
                
                if cursor.rowcount > 0:
                    render_success_message("Book deleted successfully!")
                    st.rerun()
                else:
                    render_error_message("Failed to delete book")
                    
            except Exception as e:
                render_error_message(f"Error deleting book: {str(e)}")
            finally:
                conn.close()


def send_verification_email(email: str):
    """Send verification email (placeholder)"""
    st.info("📧 Verification email feature coming soon!")


def refresh_session():
    """Refresh user session"""
    render_success_message("Session refreshed!")


def deactivate_account(user_id: int):
    """Deactivate user account"""
    db = get_db()
    success = db.users.update_user(user_id, is_active=False)
    
    if success:
        render_success_message("Account deactivated. You will be logged out.")
        # Clear session
        for key in ['session_id', 'user']:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()
    else:
        render_error_message("Failed to deactivate account")


def render_delete_account_confirmation():
    """Render account deletion confirmation"""
    st.error("⚠️ **This action cannot be undone!**")
    st.markdown("Deleting your account will:")
    st.markdown("• Permanently delete all your books and content")
    st.markdown("• Remove your profile and account data")
    st.markdown("• Cancel any active subscriptions")
    
    if st.text_input("Type 'DELETE' to confirm") == "DELETE":
        if st.button("🗑️ Permanently Delete My Account", type="primary"):
            # This would permanently delete the account
            st.error("Account deletion feature temporarily disabled for safety")
    else:
        st.info("Type 'DELETE' in the box above to enable the deletion button")
