"""
Book creator page for creating and editing books
"""
import streamlit as st
import time
import threading
from typing import Dict, List, Optional
from database.database import get_db
from ai_engine.book_generator import get_book_generator, BookGenerationRequest
from ai_engine.content_optimizer import get_content_optimizer
from ui.components import (
    render_header, render_card, render_success_message, render_error_message,
    render_chapter_editor, render_progress_bar, render_loading_spinner
)
from utils.validators import (
    validate_book_title, validate_book_description, validate_genre,
    validate_target_audience, validate_chapter_count, validate_words_per_chapter
)


def render_book_creator():
    """Render book creation/editing page"""
    # Check if editing existing book
    editing_book_id = st.session_state.get('editing_book_id')
    
    if editing_book_id:
        render_book_editor(editing_book_id)
    else:
        render_book_creation_wizard()


def render_book_creation_wizard():
    """Render the book creation wizard"""
    render_header(
        title="✍️ AI Book Creator",
        subtitle="Create amazing books with AI assistance"
    )
    
    # Creation mode selection
    creation_mode = st.radio(
        "How would you like to create your book?",
        ["🧙‍♂️ Guided AI Creation", "📝 Manual Creation", "📊 From Outline"],
        horizontal=True
    )
    
    if creation_mode == "🧙‍♂️ Guided AI Creation":
        render_ai_guided_creation()
    elif creation_mode == "📝 Manual Creation":
        render_manual_creation()
    else:
        render_outline_based_creation()


def render_ai_guided_creation():
    """Render AI-guided book creation"""
    st.markdown("### 🤖 AI-Guided Book Creation")
    st.markdown("Let our AI help you create a complete book from start to finish!")
    
    with st.form("ai_creation_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            topic = st.text_input(
                "📚 What is your book about?",
                placeholder="e.g., Python Programming, Marketing Strategies, Romance Novel"
            )
            
            genre = st.selectbox(
                "🎭 Genre",
                ["Fiction", "Non-Fiction", "Mystery", "Romance", "Science Fiction", 
                 "Fantasy", "Thriller", "Biography", "Self-Help", "Business", 
                 "Technology", "Health", "Travel", "History", "Education"]
            )
            
            target_audience = st.selectbox(
                "👥 Target Audience",
                ["General Audience", "Beginners", "Intermediate", "Advanced",
                 "Children (5-12)", "Teenagers (13-17)", "Young Adults (18-25)",
                 "Adults (26-50)", "Seniors (50+)", "Professionals", "Students"]
            )
        
        with col2:
            writing_style = st.selectbox(
                "✍️ Writing Style",
                ["Engaging and Conversational", "Professional and Formal", 
                 "Creative and Artistic", "Simple and Clear", "Academic", "Humorous"]
            )
            
            chapter_count = st.number_input(
                "📖 Number of Chapters",
                min_value=1, max_value=50, value=10
            )
            
            words_per_chapter = st.number_input(
                "📝 Words per Chapter",
                min_value=500, max_value=5000, value=1500, step=100
            )
        
        custom_instructions = st.text_area(
            "📋 Additional Instructions (Optional)",
            placeholder="Any specific requirements, themes, or ideas you'd like to include...",
            height=100
        )
        
        st.markdown("---")
        
        # Estimated completion time
        estimated_time = (chapter_count * 2) + 5  # rough estimate in minutes
        st.info(f"⏱️ Estimated completion time: {estimated_time} minutes")
        
        submit_button = st.form_submit_button(
            "🚀 Create Book with AI", 
            type="primary", 
            use_container_width=True
        )
        
        if submit_button:
            # Validate inputs
            errors = []
            
            if not topic:
                errors.append("Please specify what your book is about")
            
            if len(topic) < 3:
                errors.append("Book topic must be at least 3 characters long")
            
            if errors:
                for error in errors:
                    render_error_message(error)
                return
            
            # Create generation request
            request = BookGenerationRequest(
                topic=topic,
                genre=genre,
                target_audience=target_audience,
                writing_style=writing_style.split(" and ")[0].lower(),  # simplify style
                chapter_count=chapter_count,
                words_per_chapter=words_per_chapter,
                user_id=st.session_state.user['user_id'],
                custom_instructions=custom_instructions
            )
            
            # Start book generation
            start_ai_book_generation(request)


def start_ai_book_generation(request: BookGenerationRequest):
    """Start AI book generation process"""
    generator = get_book_generator()
    
    # Create generation session
    session_id = generator.create_generation_session(request.user_id, request)
    st.session_state.generation_session_id = session_id
    
    render_success_message("🚀 Book generation started! Please wait while AI creates your book...")
    
    # Show generation progress
    render_generation_progress(session_id, request)


def render_generation_progress(session_id: str, request: BookGenerationRequest):
    """Render book generation progress"""
    generator = get_book_generator()
    
    # Create containers for progress display
    progress_container = st.container()
    status_container = st.container()
    
    # Start generation in background (simulated)
    if f"generation_started_{session_id}" not in st.session_state:
        st.session_state[f"generation_started_{session_id}"] = True
        
        # In a real app, this would be handled by a background worker
        # For demo purposes, we'll simulate progress
        simulate_book_generation(session_id, request)
    
    # Display current progress
    progress = generator.get_generation_progress(session_id)
    
    if progress:
        with progress_container:
            render_progress_bar(
                progress.completed_steps,
                progress.total_steps,
                f"Creating your book: {progress.current_step}"
            )
        
        with status_container:
            if progress.errors:
                for error in progress.errors:
                    render_error_message(error)
            
            if progress.completed_steps >= progress.total_steps:
                render_success_message("✅ Book generation completed successfully!")
                
                if st.button("📖 View Your New Book"):
                    # Get the generated book
                    db = get_db()
                    user_books = db.books.get_user_books(request.user_id)
                    if user_books:
                        latest_book = user_books[0]  # Most recent book
                        st.session_state.editing_book_id = latest_book['book_id']
                        st.rerun()
            else:
                # Auto-refresh every 3 seconds during generation
                time.sleep(1)
                st.rerun()


def simulate_book_generation(session_id: str, request: BookGenerationRequest):
    """Simulate book generation progress (for demo)"""
    def generation_worker():
        try:
            generator = get_book_generator()
            result = generator.generate_book_async(request, session_id)
            
            # Store result in session state
            st.session_state[f"generation_result_{session_id}"] = result
            
        except Exception as e:
            st.session_state[f"generation_error_{session_id}"] = str(e)
    
    # Start generation in background thread (for demo only)
    thread = threading.Thread(target=generation_worker)
    thread.daemon = True
    thread.start()


def render_manual_creation():
    """Render manual book creation"""
    st.markdown("### 📝 Manual Book Creation")
    st.markdown("Create your book structure manually and add content chapter by chapter.")
    
    with st.form("manual_creation_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            title = st.text_input("📚 Book Title", placeholder="Enter your book title")
            genre = st.selectbox("🎭 Genre", [
                "Fiction", "Non-Fiction", "Mystery", "Romance", "Science Fiction",
                "Fantasy", "Thriller", "Biography", "Self-Help", "Business", "Technology"
            ])
        
        with col2:
            author_name = st.text_input("👤 Author Name", value=st.session_state.user['full_name'] or st.session_state.user['username'])
            target_audience = st.selectbox("👥 Target Audience", [
                "General Audience", "Beginners", "Intermediate", "Advanced",
                "Children (5-12)", "Teenagers (13-17)", "Young Adults (18-25)",
                "Adults (26-50)", "Seniors (50+)", "Professionals", "Students"
            ])
        
        description = st.text_area(
            "📄 Book Description",
            placeholder="Describe what your book is about...",
            height=100
        )
        
        submit_button = st.form_submit_button("📖 Create Book Structure", type="primary")
        
        if submit_button:
            # Validate inputs
            title_valid, title_msg = validate_book_title(title)
            if not title_valid:
                render_error_message(title_msg)
                return
            
            desc_valid, desc_msg = validate_book_description(description)
            if not desc_valid:
                render_error_message(desc_msg)
                return
            
            # Create book
            db = get_db()
            book_id = db.books.create_book(
                title=title,
                author_id=st.session_state.user['user_id'],
                description=description,
                genre=genre
            )
            
            if book_id:
                render_success_message(f"Book '{title}' created successfully!")
                st.session_state.editing_book_id = book_id
                st.rerun()
            else:
                render_error_message("Failed to create book. Please try again.")


def render_outline_based_creation():
    """Render outline-based creation"""
    st.markdown("### 📊 Create from Outline")
    st.markdown("Upload an existing outline or create one to structure your book.")
    
    # Outline input options
    outline_method = st.radio(
        "How would you like to provide your outline?",
        ["✍️ Write outline", "📁 Upload file", "🤖 Generate with AI"],
        horizontal=True
    )
    
    if outline_method == "✍️ Write outline":
        render_manual_outline_input()
    elif outline_method == "📁 Upload file":
        render_outline_file_upload()
    else:
        render_ai_outline_generation()


def render_manual_outline_input():
    """Render manual outline input"""
    st.markdown("#### ✍️ Write Your Outline")
    
    with st.form("outline_form"):
        title = st.text_input("📚 Book Title")
        description = st.text_area("📄 Description")
        
        st.markdown("**Chapters** (one per line, format: Chapter Number: Title - Summary)")
        outline_text = st.text_area(
            "Chapter Outline",
            placeholder="1: Introduction - Overview of the main concepts\n2: Getting Started - Basic setup and prerequisites\n3: Advanced Topics - Deep dive into complex ideas",
            height=200
        )
        
        if st.form_submit_button("📖 Create Book from Outline"):
            if title and outline_text:
                create_book_from_outline(title, description, outline_text)
            else:
                render_error_message("Please provide a title and outline")


def render_book_editor(book_id: int):
    """Render book editor for existing book"""
    db = get_db()
    book = db.books.get_book(book_id)
    
    if not book:
        render_error_message("Book not found")
        return
    
    # Check if user owns this book
    if book['author_id'] != st.session_state.user['user_id']:
        render_error_message("You don't have permission to edit this book")
        return
    
    render_header(
        title=f"📝 Editing: {book['title']}",
        subtitle="Manage your book content and settings"
    )
    
    # Book editor tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📖 Chapters", "⚙️ Settings", "🎯 Optimize", "📊 Analytics"])
    
    with tab1:
        render_chapters_editor(book)
    
    with tab2:
        render_book_settings(book)
    
    with tab3:
        render_content_optimization(book)
    
    with tab4:
        render_book_analytics(book)


def render_chapters_editor(book: Dict):
    """Render chapters editor"""
    db = get_db()
    chapters = db.chapters.get_book_chapters(book['book_id'])
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"### 📚 Chapters ({len(chapters)})")
    
    with col2:
        if st.button("➕ Add Chapter"):
            add_new_chapter(book['book_id'], len(chapters) + 1)
    
    if not chapters:
        st.info("No chapters yet. Add your first chapter to get started!")
        return
    
    # Display chapters
    for chapter in chapters:
        with st.expander(f"Chapter {chapter['chapter_number']}: {chapter['title']}", expanded=False):
            render_chapter_editor(
                chapter,
                on_save=lambda ch: save_chapter(ch),
                on_delete=lambda ch: delete_chapter(ch)
            )


def render_book_settings(book: Dict):
    """Render book settings"""
    st.markdown("### ⚙️ Book Settings")
    
    with st.form("book_settings"):
        title = st.text_input("Title", value=book['title'])
        description = st.text_area("Description", value=book.get('description', ''))
        genre = st.selectbox("Genre", 
            ["Fiction", "Non-Fiction", "Mystery", "Romance", "Science Fiction", "Fantasy"],
            index=0 if not book.get('genre') else ["Fiction", "Non-Fiction", "Mystery", "Romance", "Science Fiction", "Fantasy"].index(book['genre']) if book['genre'] in ["Fiction", "Non-Fiction", "Mystery", "Romance", "Science Fiction", "Fantasy"] else 0
        )
        
        col1, col2 = st.columns(2)
        with col1:
            status = st.selectbox("Status", ["draft", "published", "for_sale"], 
                index=["draft", "published", "for_sale"].index(book.get('status', 'draft'))
            )
        
        with col2:
            price = st.number_input("Price ($)", min_value=0.0, value=float(book.get('price', 0)), step=0.01)
        
        if st.form_submit_button("💾 Save Settings"):
            db = get_db()
            success = db.books.update_book(
                book['book_id'],
                title=title,
                description=description,
                genre=genre,
                status=status,
                price=price
            )
            
            if success:
                render_success_message("Book settings updated successfully!")
                st.rerun()
            else:
                render_error_message("Failed to update book settings")


def render_content_optimization(book: Dict):
    """Render content optimization tools"""
    st.markdown("### 🎯 Content Optimization")
    
    db = get_db()
    chapters = db.chapters.get_book_chapters(book['book_id'])
    
    if not chapters:
        st.info("Add chapters to access optimization tools")
        return
    
    # Overall book analysis
    total_words = sum(len(ch['content'].split()) for ch in chapters)
    avg_words_per_chapter = total_words / len(chapters) if chapters else 0
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Words", f"{total_words:,}")
    with col2:
        st.metric("Chapters", len(chapters))
    with col3:
        st.metric("Avg Words/Chapter", f"{avg_words_per_chapter:.0f}")
    
    # Content analysis for each chapter
    st.markdown("#### Chapter Analysis")
    
    optimizer = get_content_optimizer()
    
    for chapter in chapters:
        with st.expander(f"Chapter {chapter['chapter_number']}: {chapter['title']}"):
            content = chapter.get('content', '')
            if content:
                analysis = optimizer.analyze_content_quality(content)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.json(analysis)
                
                with col2:
                    suggestions = optimizer.suggest_improvements(content)
                    if suggestions:
                        st.markdown("**Suggestions:**")
                        for suggestion in suggestions:
                            st.markdown(f"• {suggestion['message']}")
                    
                    if st.button(f"🔧 Optimize Chapter {chapter['chapter_number']}"):
                        optimized_content = optimizer.enhance_content_with_ai(content)
                        # Update chapter with optimized content
                        db.chapters.update_chapter(chapter['chapter_id'], content=optimized_content)
                        render_success_message("Chapter optimized successfully!")
                        st.rerun()


def render_book_analytics(book: Dict):
    """Render book analytics"""
    st.markdown("### 📊 Book Analytics")
    
    # Mock analytics data
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Views", "1,234", "+12%")
    with col2:
        st.metric("Downloads", "45", "+5%")
    with col3:
        st.metric("Rating", "4.5⭐", "+0.2")
    with col4:
        st.metric("Revenue", "$67.80", "+15%")
    
    # Reading time chart
    st.markdown("#### Reading Progress")
    st.info("Analytics features coming soon!")


def add_new_chapter(book_id: int, chapter_number: int):
    """Add a new chapter"""
    db = get_db()
    chapter_id = db.chapters.create_chapter(
        book_id=book_id,
        chapter_number=chapter_number,
        title=f"Chapter {chapter_number}",
        content="# Chapter Content\n\nWrite your chapter content here..."
    )
    
    if chapter_id:
        render_success_message(f"Chapter {chapter_number} added successfully!")
        st.rerun()
    else:
        render_error_message("Failed to add chapter")


def save_chapter(chapter: Dict):
    """Save chapter changes"""
    db = get_db()
    success = db.chapters.update_chapter(
        chapter['chapter_id'],
        content=chapter['content']
    )
    
    if success:
        render_success_message("Chapter saved successfully!")
    else:
        render_error_message("Failed to save chapter")


def delete_chapter(chapter: Dict):
    """Delete a chapter"""
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM chapters WHERE chapter_id = ?', (chapter['chapter_id'],))
    success = cursor.rowcount > 0
    
    conn.commit()
    conn.close()
    
    if success:
        render_success_message("Chapter deleted successfully!")
        st.rerun()
    else:
        render_error_message("Failed to delete chapter")


def create_book_from_outline(title: str, description: str, outline_text: str):
    """Create book from outline text"""
    # Parse outline
    lines = outline_text.strip().split('\n')
    chapters = []
    
    for line in lines:
        line = line.strip()
        if line and ':' in line:
            try:
                parts = line.split(':', 1)
                chapter_num = int(parts[0].strip())
                title_and_summary = parts[1].strip()
                
                if ' - ' in title_and_summary:
                    ch_title, summary = title_and_summary.split(' - ', 1)
                else:
                    ch_title = title_and_summary
                    summary = "Chapter content to be written"
                
                chapters.append({
                    'number': chapter_num,
                    'title': ch_title.strip(),
                    'summary': summary.strip()
                })
            except ValueError:
                continue
    
    if not chapters:
        render_error_message("Could not parse outline. Please check the format.")
        return
    
    # Create book
    db = get_db()
    book_id = db.books.create_book(
        title=title,
        author_id=st.session_state.user['user_id'],
        description=description,
        genre="Non-Fiction"  # Default
    )
    
    if book_id:
        # Create chapters
        for chapter in chapters:
            db.chapters.create_chapter(
                book_id=book_id,
                chapter_number=chapter['number'],
                title=chapter['title'],
                content=f"# {chapter['title']}\n\n{chapter['summary']}\n\n[Write your chapter content here...]"
            )
        
        render_success_message(f"Book '{title}' created with {len(chapters)} chapters!")
        st.session_state.editing_book_id = book_id
        st.rerun()
    else:
        render_error_message("Failed to create book")


def render_outline_file_upload():
    """Render outline file upload"""
    st.markdown("#### 📁 Upload Outline File")
    
    uploaded_file = st.file_uploader(
        "Choose an outline file",
        type=['txt', 'md'],
        help="Upload a text or markdown file containing your book outline"
    )
    
    if uploaded_file:
        content = uploaded_file.read().decode('utf-8')
        st.text_area("Outline Content", value=content, height=200, disabled=True)
        
        title = st.text_input("Book Title")
        description = st.text_area("Description")
        
        if st.button("📖 Create Book from File"):
            if title:
                create_book_from_outline(title, description, content)
            else:
                render_error_message("Please provide a book title")


def render_ai_outline_generation():
    """Render AI outline generation"""
    st.markdown("#### 🤖 Generate Outline with AI")
    
    with st.form("ai_outline_form"):
        topic = st.text_input("Book Topic", placeholder="What should your book be about?")
        genre = st.selectbox("Genre", ["Non-Fiction", "Fiction", "Self-Help", "Technology", "Business"])
        chapter_count = st.number_input("Number of Chapters", min_value=3, max_value=20, value=8)
        
        if st.form_submit_button("🎯 Generate Outline"):
            if topic:
                generate_ai_outline(topic, genre, chapter_count)
            else:
                render_error_message("Please provide a topic")


def generate_ai_outline(topic: str, genre: str, chapter_count: int):
    """Generate outline using AI"""
    with st.spinner("Generating outline with AI..."):
        try:
            from ai_engine.groq_client import get_groq_client
            groq_client = get_groq_client()
            
            outline = groq_client.generate_book_outline(
                topic=topic,
                genre=genre,
                target_audience="General Audience",
                chapter_count=chapter_count
            )
            
            # Display generated outline
            st.success("Outline generated successfully!")
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Generated Title:**")
                st.write(outline.get('title', 'Untitled'))
                
                st.markdown("**Description:**")
                st.write(outline.get('description', 'No description'))
            
            with col2:
                st.markdown("**Chapters:**")
                for chapter in outline.get('chapters', []):
                    st.write(f"{chapter['chapter_number']}: {chapter['title']}")
            
            if st.button("📖 Create Book from This Outline"):
                # Convert outline to text format
                outline_text = ""
                for chapter in outline.get('chapters', []):
                    outline_text += f"{chapter['chapter_number']}: {chapter['title']} - {chapter['summary']}\n"
                
                create_book_from_outline(
                    outline['title'],
                    outline['description'],
                    outline_text
                )
                
        except Exception as e:
            render_error_message(f"Failed to generate outline: {str(e)}")
