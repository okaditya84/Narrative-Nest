"""
Main Streamlit Application for AI E-book Generator
"""
import os
import sys
import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

# Import modules
from database.database import init_db
from auth.session_manager import get_session_manager
from ui.styles import MAIN_CSS
from ui.components import render_header, render_card, render_success_message, render_error_message
from ui.pages.auth_page import render_auth_page
from ui.pages.dashboard import render_dashboard
from ui.pages.book_creator import render_book_creator
from ui.pages.marketplace import render_marketplace
from ui.pages.profile import render_profile


# Page configuration
st.set_page_config(
    page_title="AI E-book Generator",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom CSS
st.markdown(MAIN_CSS, unsafe_allow_html=True)

# Initialize database
db = init_db()
session_manager = get_session_manager()


def check_authentication():
    """Check if user is authenticated"""
    session_id = st.session_state.get('session_id')
    if session_id:
        user_data = session_manager.validate_session(session_id)
        if user_data:
            st.session_state.user = user_data
            return True
        else:
            # Invalid session, clear it
            if 'session_id' in st.session_state:
                del st.session_state.session_id
            if 'user' in st.session_state:
                del st.session_state.user
    return False


def render_sidebar():
    """Render sidebar navigation"""
    with st.sidebar:
        st.markdown("## 📚 AI E-book Generator")
        
        if 'user' in st.session_state:
            user = st.session_state.user
            st.markdown(f"### Welcome, {user['username']}!")
            
            # Navigation menu
            page = st.selectbox(
                "Navigate to:",
                ["Dashboard", "Create Book", "Marketplace", "My Profile", "Logout"],
                key="navigation"
            )
            
            if page == "Logout":
                if st.button("Confirm Logout"):
                    session_manager.invalidate_session(st.session_state.get('session_id'))
                    for key in ['session_id', 'user', 'current_page']:
                        if key in st.session_state:
                            del st.session_state[key]
                    st.rerun()
            else:
                st.session_state.current_page = page
            
            # User stats in sidebar
            st.markdown("---")
            st.markdown("### Quick Stats")
            st.metric("Books Created", user.get('total_books_created', 0))
            st.metric("Books Purchased", user.get('total_books_purchased', 0))
            
        else:
            st.markdown("### Please sign in to continue")
            st.markdown("Create amazing books with AI assistance!")


def render_main_content():
    """Render main content based on current page"""
    if 'user' not in st.session_state:
        render_auth_page()
    else:
        current_page = st.session_state.get('current_page', 'Dashboard')
        
        if current_page == "Dashboard":
            render_dashboard()
        elif current_page == "Create Book":
            render_book_creator()
        elif current_page == "Marketplace":
            render_marketplace()
        elif current_page == "My Profile":
            render_profile()
        else:
            render_dashboard()


def main():
    """Main application function"""
    # Check authentication
    is_authenticated = check_authentication()
    
    # Render sidebar
    render_sidebar()
    
    # Render main content
    render_main_content()
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666; font-size: 0.9rem;'>"
        "© 2024 AI E-book Generator. Built with ❤️ using Streamlit and Groq AI."
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
