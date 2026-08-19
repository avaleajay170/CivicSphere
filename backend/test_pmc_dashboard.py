import requests
import json

def test_pmc_dashboard():
    base_url = "http://127.0.0.1:5000"
    
    print("🧪 Testing PMC Dashboard Implementation\n")
    
    # Step 1: Login as PMC admin
    print("1️⃣ Logging in as PMC admin...")
    login_response = requests.post(f"{base_url}/login", json={
        "email": "admin@pmc.gov.in",
        "password": "PMCAdmin@2024"
    })
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        print(f"   Response: {login_response.json()}")
        return
    
    print("✅ Login successful!")
    session_cookies = login_response.cookies
    
    # Step 2: Test /api/pmc/complaints
    print("\n2️⃣ Testing /api/pmc/complaints endpoint...")
    complaints_response = requests.get(
        f"{base_url}/api/pmc/complaints",
        cookies=session_cookies
    )
    
    if complaints_response.status_code == 200:
        complaints = complaints_response.json()
        print(f"✅ Complaints endpoint works!")
        print(f"   Total complaints: {len(complaints)}")
        if complaints:
            print(f"   Sample complaint: {complaints[0]['category']}")
    else:
        print(f"❌ Complaints endpoint failed: {complaints_response.status_code}")
        print(f"   Response: {complaints_response.json()}")
    
    # Step 3: Test /api/pmc/analytics
    print("\n3️⃣ Testing /api/pmc/analytics endpoint...")
    analytics_response = requests.get(
        f"{base_url}/api/pmc/analytics",
        cookies=session_cookies
    )
    
    if analytics_response.status_code == 200:
        analytics = analytics_response.json()
        print(f"✅ Analytics endpoint works!")
        print(f"   Total complaints: {analytics.get('total_complaints', 0)}")
        print(f"   Pending: {analytics.get('pending', 0)}")
        print(f"   Resolved: {analytics.get('resolved', 0)}")
        print(f"   Escalated: {analytics.get('escalated', 0)}")
        print(f"   Top category: {analytics.get('top_category', 'N/A')}")
        print(f"   Avg resolution time: {analytics.get('avg_resolution_time', 0)} days")
        print(f"   Escalation rate: {analytics.get('escalation_rate', 0)}%")
    else:
        print(f"❌ Analytics endpoint failed: {analytics_response.status_code}")
        print(f"   Response: {analytics_response.json()}")
    
    # Step 4: Test /api/pmc/heatmap
    print("\n4️⃣ Testing /api/pmc/heatmap endpoint...")
    heatmap_response = requests.get(
        f"{base_url}/api/pmc/heatmap",
        cookies=session_cookies
    )
    
    if heatmap_response.status_code == 200:
        heatmap = heatmap_response.json()
        print(f"✅ Heatmap endpoint works!")
        print(f"   Total locations: {len(heatmap)}")
        if heatmap:
            print(f"   Sample location: ({heatmap[0]['lat']}, {heatmap[0]['lng']})")
    else:
        print(f"❌ Heatmap endpoint failed: {heatmap_response.status_code}")
        print(f"   Response: {heatmap_response.json()}")
    
    # Step 5: Test dashboard page access
    print("\n5️⃣ Testing /pmc-dashboard page access...")
    dashboard_response = requests.get(
        f"{base_url}/pmc-dashboard",
        cookies=session_cookies
    )
    
    if dashboard_response.status_code == 200:
        print(f"✅ PMC dashboard page accessible!")
        print(f"   Page size: {len(dashboard_response.text)} bytes")
    else:
        print(f"❌ Dashboard page failed: {dashboard_response.status_code}")
    
    print("\n" + "="*50)
    print("🎉 PMC Dashboard Testing Complete!")
    print("="*50)

if __name__ == "__main__":
    try:
        test_pmc_dashboard()
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Flask server!")
        print("   Make sure the server is running: python app.py")
    except Exception as e:
        print(f"❌ Error: {e}")

