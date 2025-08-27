"""
Authentication page for login and registration
"""
import streamlit as st
from auth.authentication import get_auth_manager
from auth.session_manager import get_session_manager
from ui.styles import AUTHENTICATION_CSS
from ui.components import render_success_message, render_error_message
from utils.validators import validate_email, validate_username, validate_password


def render_auth_page():
    """Render authentication page"""
    st.markdown(AUTHENTICATION_CSS, unsafe_allow_html=True)
    
    # Check if registration was successful
    if st.session_state.get('registration_success', False):
        st.success("🎉 Account created successfully! Please sign in below.")
        # Clear the success flag
        st.session_state.registration_success = False
    
    # Center the auth form
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown('<div class="auth-container">', unsafe_allow_html=True)
        
        # Toggle between login and register
        auth_mode = st.radio(
            "Choose an option:",
            ["Sign In", "Sign Up"],
            horizontal=True,
            key="auth_mode"
        )
        
        if auth_mode == "Sign In":
            render_login_form()
        else:
            render_register_form()
        
        st.markdown('</div>', unsafe_allow_html=True)


def render_login_form():
    """Render login form"""
    st.markdown("""
    <div class="auth-header">
        <h2>Welcome Back!</h2>
        <p>Sign in to continue your book creation journey</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("login_form"):
        email = st.text_input("Email Address", placeholder="Enter your email")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        remember_me = st.checkbox("Remember me")
        
        submit_button = st.form_submit_button("Sign In", type="primary", use_container_width=True)
        
        if submit_button:
            if not email or not password:
                render_error_message("Please fill in all fields")
                return
            
            # Validate email format
            email_valid, email_msg = validate_email(email)
            if not email_valid:
                render_error_message(email_msg)
                return
            
            # Authenticate user
            auth_manager = get_auth_manager()
            success, message, user_data = auth_manager.authenticate_user(email, password)
            
            if success:
                # Create session
                session_manager = get_session_manager()
                session_id = session_manager.create_session(user_data['user_id'])
                
                # Store in session state
                st.session_state.session_id = session_id
                st.session_state.user = user_data
                st.session_state.current_page = "Dashboard"
                
                render_success_message("Login successful! Redirecting...")
                st.rerun()
            else:
                render_error_message(message)
    
    st.markdown("""
    <div class="auth-footer">
        <p>Don't have an account? Switch to <strong>Sign Up</strong> above.</p>
    </div>
    """, unsafe_allow_html=True)


def render_register_form():
    """Render registration form"""
    st.markdown("""
    <div class="auth-header">
        <h2>Create Account</h2>
        <p>Join thousands of authors creating amazing books with AI</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("register_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            first_name = st.text_input("First Name", placeholder="John")
        
        with col2:
            last_name = st.text_input("Last Name", placeholder="Doe")
        
        username = st.text_input("Username", placeholder="Choose a unique username")
        email = st.text_input("Email Address", placeholder="your.email@example.com")
        
        col1, col2 = st.columns(2)
        with col1:
            password = st.text_input("Password", type="password", placeholder="Create a strong password")
        with col2:
            confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
        
        bio = st.text_area("Bio (Optional)", placeholder="Tell us about yourself...", height=100)
        
        # Terms and conditions
        agree_terms = st.checkbox("I agree to the Terms of Service and Privacy Policy")
        
        submit_button = st.form_submit_button("Create Account", type="primary", use_container_width=True)
        
        if submit_button:
            # Validation
            errors = []
            
            if not username or not email or not password or not confirm_password:
                errors.append("Please fill in all required fields")
            
            if password != confirm_password:
                errors.append("Passwords do not match")
            
            if not agree_terms:
                errors.append("Please agree to the Terms of Service and Privacy Policy")
            
            # Validate email
            email_valid, email_msg = validate_email(email)
            if not email_valid:
                errors.append(email_msg)
            
            # Validate username
            username_valid, username_msg = validate_username(username)
            if not username_valid:
                errors.append(username_msg)
            
            # Validate password
            password_valid, password_msg = validate_password(password)
            if not password_valid:
                errors.append(password_msg)
            
            if errors:
                for error in errors:
                    render_error_message(error)
                return
            
            # Register user
            auth_manager = get_auth_manager()
            full_name = f"{first_name} {last_name}".strip() if first_name or last_name else None
            
            success, message, user_id = auth_manager.register_user(
                username=username,
                email=email,
                password=password,
                full_name=full_name,
                bio=bio if bio else None
            )
            
            if success:
                render_success_message("Account created successfully! Please sign in.")
                # Set a flag to show success and prompt to switch to sign in
                st.session_state.registration_success = True
                st.rerun()
            else:
                render_error_message(message)
    
    st.markdown("""
    <div class="auth-footer">
        <p>Already have an account? Switch to <strong>Sign In</strong> above.</p>
        <p>After registration, please switch to Sign In to log into your new account.</p>
    </div>
    """, unsafe_allow_html=True)
