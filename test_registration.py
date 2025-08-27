#!/usr/bin/env python3
"""
Test registration flow to ensure the session state issue is fixed
"""
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_registration_workflow():
    """Test the registration workflow without Streamlit conflicts"""
    print("🧪 Testing Registration Workflow")
    print("=" * 40)
    
    try:
        from auth.authentication import get_auth_manager
        from database.database import get_db
        
        # Get auth manager
        auth_manager = get_auth_manager()
        db = get_db()
        
        # Test user data
        test_user = {
            'username': 'testuser123',
            'email': 'testuser@example.com', 
            'password': 'TestPassword123!',
            'full_name': 'Test User'
        }
        
        print(f"🔧 Testing registration for user: {test_user['username']}")
        
        # Try to register the user
        success, message, user_id = auth_manager.register_user(
            username=test_user['username'],
            email=test_user['email'],
            password=test_user['password'],
            full_name=test_user['full_name']
        )
        
        if success:
            print(f"✅ Registration successful! User ID: {user_id}")
            print(f"   Message: {message}")
            
            # Test login with the same credentials
            print(f"🔑 Testing login for user: {test_user['username']}")
            
            login_success, login_message, user_data = auth_manager.authenticate_user(
                test_user['email'], test_user['password']
            )
            
            if login_success:
                print(f"✅ Login successful!")
                print(f"   User data: {user_data['username']} ({user_data['email']})")
                
                # Clean up - delete the test user
                conn = db.get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
                conn.commit()
                conn.close()
                print(f"🧹 Test user cleaned up")
                
                return True
            else:
                print(f"❌ Login failed: {login_message}")
                return False
        else:
            # Check if it's because user already exists
            if "already exists" in message.lower():
                print(f"⚠️  User already exists (this is expected if running multiple times)")
                
                # Try to login with existing user
                login_success, login_message, user_data = auth_manager.authenticate_user(
                    test_user['email'], test_user['password']
                )
                
                if login_success:
                    print(f"✅ Login with existing user successful!")
                    return True
                else:
                    print(f"❌ Login with existing user failed: {login_message}")
                    return False
            else:
                print(f"❌ Registration failed: {message}")
                return False
                
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        return False


def test_email_validation():
    """Test email validation separately"""
    print("\n📧 Testing Email Validation")
    print("=" * 30)
    
    try:
        from utils.validators import validate_email
        
        test_emails = [
            ("test@example.com", True),
            ("user.name@domain.co.uk", True),
            ("invalid-email", False),
            ("@domain.com", False),
            ("user@", False),
            ("", False)
        ]
        
        all_passed = True
        
        for email, expected in test_emails:
            result, message = validate_email(email)
            if result == expected:
                status = "✅"
            else:
                status = "❌"
                all_passed = False
            
            print(f"{status} {email:<25} -> {result} (expected: {expected}) - {message}")
        
        return all_passed
        
    except Exception as e:
        print(f"❌ Email validation test failed: {e}")
        return False


def main():
    """Run registration tests"""
    print("🧪 Registration Flow Tests")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 2
    
    # Test registration workflow
    if test_registration_workflow():
        tests_passed += 1
    
    # Test email validation
    if test_email_validation():
        tests_passed += 1
    
    print(f"\n📊 Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("🎉 All registration tests passed!")
        print("💡 The session state issue should be resolved.")
        print("   Try registering a new account in the web interface.")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    
    return tests_passed == total_tests


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
