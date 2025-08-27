# AI E-book Generator with Marketplace

A comprehensive AI-powered e-book generator with an integrated marketplace for buying and selling books.

## Features

### 🔐 User Management
- User registration and authentication
- Profile management with preferences
- Session management and security

### 📚 Interactive Book Creation
- Guided agentic workflow for book creation
- Chapter-by-chapter development with AI assistance
- Multiple genres, tones, and styles
- Real-time preview and editing
- Batch processing with API rate limiting
- Personalized recommendations and helpers

### 🛒 Marketplace
- Browse and purchase books
- Author dashboard for book management
- User reviews and ratings
- Secure payment integration (placeholder)
- Book download and management

### 🤖 AI Integration
- Groq Cloud API for LLM calls
- Intelligent content generation
- Style and tone adaptation
- Content optimization

## Technology Stack

- **Frontend**: Streamlit with custom CSS
- **Backend**: Python with SQLite
- **AI**: Groq Cloud API
- **Database**: SQLite for user and book management
- **Authentication**: Custom session management

## Installation

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up environment variables in `.env`
4. Run the application: `streamlit run app.py`

## Project Structure

```
AI E-book generator/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── database/
│   ├── __init__.py
│   ├── models.py         # Database models
│   ├── database.py       # Database connection and setup
│   └── seed_data.py      # Sample data for testing
├── auth/
│   ├── __init__.py
│   ├── authentication.py # User authentication
│   └── session_manager.py # Session management
├── ai_engine/
│   ├── __init__.py
│   ├── groq_client.py    # Groq API integration
│   ├── book_generator.py # Book generation logic
│   └── content_optimizer.py # Content optimization
├── ui/
│   ├── __init__.py
│   ├── components.py     # Reusable UI components
│   ├── pages/           # Page-specific UI
│   │   ├── __init__.py
│   │   ├── auth_page.py
│   │   ├── dashboard.py
│   │   ├── book_creator.py
│   │   ├── marketplace.py
│   │   └── profile.py
│   └── styles.py        # Custom CSS styling
├── utils/
│   ├── __init__.py
│   ├── validators.py    # Input validation
│   ├── helpers.py       # Utility functions
│   └── rate_limiter.py  # API rate limiting
├── static/
│   ├── css/
│   ├── js/
│   └── images/
└── books/               # Generated books storage
    ├── drafts/
    └── published/
```

## Configuration

1. Copy `.env.example` to `.env`
2. Add your Groq API key
3. Configure database settings
4. Set security keys

## License

MIT License
