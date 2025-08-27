#!/usr/bin/env python3
"""
Setup and startup script for AI E-book Generator
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path


def print_banner():
    """Print startup banner"""
    print("=" * 60)
    print("🤖 AI E-book Generator Setup & Startup Script")
    print("=" * 60)
    print()


def check_python_version():
    """Check if Python version is compatible"""
    print("📋 Checking Python version...")
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required!")
        print(f"   Current version: {sys.version}")
        return False
    
    print(f"✅ Python {sys.version.split()[0]} detected")
    return True


def check_env_file():
    """Check if .env file exists, create from example if not"""
    print("\n🔧 Checking environment configuration...")
    
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists():
        if env_example.exists():
            shutil.copy(env_example, env_file)
            print("📝 Created .env file from .env.example")
            print("⚠️  Please edit .env file and add your Groq API key!")
            return False
        else:
            print("❌ Error: .env.example file not found!")
            return False
    else:
        print("✅ .env file exists")
        
        # Check if API key is set
        with open(env_file, 'r') as f:
            content = f.read()
            if "your_groq_api_key_here" in content:
                print("⚠️  Warning: Please update your Groq API key in .env file!")
                return False
    
    return True


def install_requirements():
    """Install Python requirements"""
    print("\n📦 Installing Python packages...")
    
    requirements_file = Path("requirements.txt")
    if not requirements_file.exists():
        print("❌ Error: requirements.txt not found!")
        return False
    
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], check=True, capture_output=True)
        print("✅ All packages installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing packages: {e}")
        print("   Try running: pip install -r requirements.txt")
        return False


def initialize_database():
    """Initialize the database"""
    print("\n🗄️  Initializing database...")
    
    try:
        from database.database import get_db
        
        # Initialize database
        db = get_db()
        conn = db.get_connection()
        
        # Check if tables exist
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        if len(tables) > 0:
            print(f"✅ Database initialized with {len(tables)} tables")
        else:
            print("⚠️  Database tables not found, they will be created on first run")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        return False


def check_groq_connection():
    """Test Groq API connection"""
    print("\n🔗 Testing Groq API connection...")
    
    try:
        from ai_engine.groq_client import GroqClient
        import os
        
        # Load environment variables
        from dotenv import load_dotenv
        load_dotenv()
        
        api_key = os.getenv('GROQ_API_KEY')
        if not api_key or api_key == 'your_groq_api_key_here':
            print("⚠️  Groq API key not configured")
            return False
        
        # Test connection
        client = GroqClient()
        test_response = client.generate_text("Hello", max_tokens=10)
        
        if test_response:
            print("✅ Groq API connection successful")
            return True
        else:
            print("❌ Groq API connection failed")
            return False
            
    except Exception as e:
        print(f"⚠️  Could not test Groq connection: {e}")
        return False


def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = [
        "books",
        "temp",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    
    print("✅ All directories created")


def run_application():
    """Start the Streamlit application"""
    print("\n🚀 Starting AI E-book Generator...")
    print("   Opening in your default browser...")
    print("   Press Ctrl+C to stop the application")
    print()
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.headless", "false",
            "--server.port", "8501"
        ])
    except KeyboardInterrupt:
        print("\n👋 Application stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting application: {e}")


def main():
    """Main setup and startup function"""
    print_banner()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check environment file
    env_ready = check_env_file()
    
    # Install requirements
    if not install_requirements():
        print("\n❌ Setup failed at package installation")
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Initialize database
    initialize_database()
    
    # Check API connection if env is ready
    if env_ready:
        check_groq_connection()
    
    print("\n" + "=" * 60)
    
    if not env_ready:
        print("⚠️  Setup completed with warnings!")
        print("   Please edit .env file with your Groq API key")
        print("   Then run: python start.py")
    else:
        print("✅ Setup completed successfully!")
        print("\nStarting application...")
        run_application()


if __name__ == "__main__":
    main()
