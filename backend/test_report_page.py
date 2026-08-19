"""
Test script for Citizen Report Issue page
Tests all critical functionality:
1. Camera access (simulated)
2. Geolocation verification
3. Constituencies API
4. Complaint submission
5. Ward dashboard reflection
"""

import requests
import json
import base64

BASE_URL = "http://127.0.0.1:5000"

def test_report_page_flow():
    print("🧪 Testing Citizen Report Issue Page Flow\n")
    
    # Step 1: Test constituencies API
    print("1️⃣ Testing /api/constituencies endpoint...")
    constituencies_response = requests.get(f"{BASE_URL}/api/constituencies")
    
    if constituencies_response.status_code == 200:
        constituencies = constituencies_response.json()
        print(f"✅ Constituencies API works!")
        print(f"   Total constituencies: {len(constituencies)}")
        if constituencies:
            print(f"   Sample: {constituencies[0]}")
            print(f"   ID format: {constituencies[0]['id']}")
            print(f"   Name: {constituencies[0]['name']}")
    else:
        print(f"❌ Constituencies API failed: {constituencies_response.status_code}")
        return
    
    # Step 2: Test location verification
    print("\n2️⃣ Testing /verify-location endpoint...")
    # Pune coordinates (inside boundary)
    pune_coords = {"latitude": 18.5204, "longitude": 73.8567}
    
    location_response = requests.post(
        f"{BASE_URL}/verify-location",
        json=pune_coords
    )
    
    if location_response.status_code == 200:
        location_data = location_response.json()
        print(f"✅ Location verification works!")
        print(f"   Inside Pune: {location_data.get('inside_pune')}")
    else:
        print(f"❌ Location verification failed: {location_response.status_code}")
        return
    
    # Step 3: Register/Login as citizen
    print("\n3️⃣ Logging in as test citizen...")
    
    # Try to register first
    signup_data = {
        "name": "Test Citizen",
        "email": "test.citizen@example.com",
        "password": "Test@123",
        "role": "citizen"
    }
    
    signup_response = requests.post(f"{BASE_URL}/api/signup", json=signup_data)
    
    # Login
    login_response = requests.post(
        f"{BASE_URL}/login",
        json={
            "email": "test.citizen@example.com",
            "password": "Test@123"
        }
    )
    
    if login_response.status_code == 200:
        print("✅ Citizen logged in successfully!")
        session_cookies = login_response.cookies
        user_data = login_response.json()
        print(f"   User ID: {user_data.get('user_id')}")
    else:
        print(f"❌ Login failed: {login_response.status_code}")
        print(f"   Response: {login_response.json()}")
        return
    
    # Step 4: Submit a test complaint
    print("\n4️⃣ Submitting test complaint...")
    
    # Create a small test image (1x1 pixel)
    test_image = "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAv/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwCwAA8A/9k="
    
    # Use first constituency from the list
    test_constituency = constituencies[0]['id']
    
    complaint_data = {
        "category": "Pothole",
        "description": "Test complaint - Large pothole on main road causing traffic issues",
        "latitude": pune_coords["latitude"],
        "longitude": pune_coords["longitude"],
        "constituency": test_constituency,
        "image": test_image
    }
    
    print(f"   Submitting to constituency: {test_constituency}")
    
    complaint_response = requests.post(
        f"{BASE_URL}/submit-complaint",
        json=complaint_data,
        cookies=session_cookies
    )
    
    if complaint_response.status_code == 201:
        complaint_result = complaint_response.json()
        print("✅ Complaint submitted successfully!")
        print(f"   Complaint ID: {complaint_result.get('complaint_id')}")
        print(f"   AI Classification: {complaint_result.get('ai_classification')}")
        complaint_id = complaint_result.get('complaint_id')
    else:
        print(f"❌ Complaint submission failed: {complaint_response.status_code}")
        print(f"   Response: {complaint_response.json()}")
        return
    
    # Step 5: Verify complaint appears in ward dashboard
    print("\n5️⃣ Verifying complaint appears in ward dashboard...")
    
    # Find ward admin for this constituency
    print(f"   Looking for ward admin with constituency: {test_constituency}")
    
    # Login as ward admin
    ward_email = f"{test_constituency}.admin@pmc.gov.in"
    ward_password = f"{test_constituency.replace('_', ' ').title().replace(' ', '')}@123"
    
    print(f"   Ward admin email: {ward_email}")
    
    ward_login_response = requests.post(
        f"{BASE_URL}/login",
        json={
            "email": ward_email,
            "password": ward_password
        }
    )
    
    if ward_login_response.status_code == 200:
        print("✅ Ward admin logged in successfully!")
        ward_session = ward_login_response.cookies
        ward_user = ward_login_response.json()
        ward_admin_id = ward_user.get('user_id')
        
        # Fetch ward complaints
        ward_complaints_response = requests.get(
            f"{BASE_URL}/api/ward/complaints/{ward_admin_id}",
            cookies=ward_session
        )
        
        if ward_complaints_response.status_code == 200:
            ward_complaints = ward_complaints_response.json()
            print(f"✅ Ward complaints fetched!")
            print(f"   Total complaints in ward: {len(ward_complaints)}")
            
            # Check if our complaint is in the list
            found = False
            for c in ward_complaints:
                if c.get('id') == complaint_id:
                    found = True
                    print(f"\n✅ COMPLAINT FOUND IN WARD DASHBOARD!")
                    print(f"   Category: {c.get('category')}")
                    print(f"   Status: {c.get('status')}")
                    print(f"   Priority: {c.get('priority')}")
                    print(f"   Department: {c.get('department_to_notify')}")
                    break
            
            if not found:
                print(f"\n❌ COMPLAINT NOT FOUND IN WARD DASHBOARD!")
                print(f"   Expected complaint ID: {complaint_id}")
                print(f"   Complaints in dashboard: {[c.get('id') for c in ward_complaints]}")
        else:
            print(f"❌ Failed to fetch ward complaints: {ward_complaints_response.status_code}")
    else:
        print(f"❌ Ward admin login failed: {ward_login_response.status_code}")
        print(f"   Tried: {ward_email} / {ward_password}")
    
    print("\n" + "="*60)
    print("🎉 Report Page Flow Test Complete!")
    print("="*60)

if __name__ == "__main__":
    try:
        test_report_page_flow()
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Flask server!")
        print("   Make sure the server is running: python app.py")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

