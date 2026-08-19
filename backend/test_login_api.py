import requests
import json

def test_login_api():
    url = "http://127.0.0.1:5000/login"
    
    credentials = {
        "email": "admin@pmc.gov.in",
        "password": "PMCAdmin@2024"
    }
    
    print("🔍 Testing Login API Endpoint...\n")
    print(f"URL: {url}")
    print(f"Credentials: {json.dumps(credentials, indent=2)}\n")
    
    try:
        response = requests.post(url, json=credentials)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")
        
        if response.status_code == 200:
            print("✅ Login API works correctly!")
            print("\n📋 Use these exact credentials in the browser:")
            print(f"   Email: admin@pmc.gov.in")
            print(f"   Password: PMCAdmin@2024")
        else:
            print("❌ Login failed!")
            print(f"   Error: {response.json().get('error')}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Flask server!")
        print("   Make sure the server is running: python app.py")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_login_api()

