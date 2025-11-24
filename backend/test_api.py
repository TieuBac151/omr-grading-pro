import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_authentication():
    """Test login endpoint"""
    print("Testing authentication...")
    
    login_data = {
        "email": "admin@school.edu.vn",
        "password": "admin123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    
    if response.status_code == 200:
        token_data = response.json()
        print("✓ Login successful")
        return token_data["access_token"]
    else:
        print(f"✗ Login failed: {response.text}")
        return None

def test_protected_endpoints(token):
    """Test endpoints that require authentication"""
    headers = {"Authorization": f"Bearer {token}"}
    
    print("\nTesting protected endpoints...")
    
    # Test getting teacher profile
    response = requests.get(f"{BASE_URL}/teachers/me", headers=headers)
    if response.status_code == 200:
        print("✓ Get teacher profile: OK")
    else:
        print(f"✗ Get teacher profile failed: {response.text}")
    
    # Test getting classes
    response = requests.get(f"{BASE_URL}/classes/", headers=headers)
    if response.status_code == 200:
        classes = response.json()
        print(f"✓ Get classes: {len(classes)} classes found")
    else:
        print(f"✗ Get classes failed: {response.text}")
    
    # Test getting templates
    response = requests.get(f"{BASE_URL}/templates/", headers=headers)
    if response.status_code == 200:
        templates = response.json()
        print(f"✓ Get templates: {len(templates)} templates found")
    else:
        print(f"✗ Get templates failed: {response.text}")

def main():
    print("OMR Grading Pro - API Testing")
    print("=" * 40)
    
    # Test authentication
    token = test_authentication()
    
    if token:
        # Test protected endpoints
        test_protected_endpoints(token)
        
        print("\n🎉 API testing completed successfully!")
    else:
        print("\n❌ API testing failed!")

if __name__ == "__main__":
    main()