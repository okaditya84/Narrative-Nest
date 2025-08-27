#!/usr/bin/env python3
"""
Debug the email validation issue
"""
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def debug_email_validation():
    """Debug email validation"""
    print("🔍 Debugging Email Validation")
    print("=" * 40)
    
    try:
        from auth.authentication import get_auth_manager
        
        auth_manager = get_auth_manager()
        test_email = "testuser@example.com"
        
        print(f"Testing email: {test_email}")
        
        # Test the email validation directly
        is_valid = auth_manager.validate_email_format(test_email)
        print(f"Email validation result: {is_valid}")
        
        if is_valid:
            print("✅ Email validation passed")
            
            # Test if email is already registered
            from database.database import get_db
            db = get_db()
            existing_user = db.users.get_user_by_email(test_email)
            
            if existing_user:
                print(f"⚠️  Email is already registered: {existing_user}")
                print("   This is why registration fails")
            else:
                print("✅ Email is not already registered")
                
        else:
            print("❌ Email validation failed")
            
        return True
        
    except Exception as e:
        print(f"❌ Debug failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    debug_email_validation()
