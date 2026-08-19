from mongo_config import users_collection
from werkzeug.security import check_password_hash

def test_login():
    print("🔍 Testing PMC Admin Login...\n")
    
    # Test credentials
    test_email = "admin@pmc.gov.in"
    test_password = "PMCAdmin@2024"
    
    print(f"Attempting login with:")
    print(f"  Email: '{test_email}'")
    print(f"  Password: '{test_password}'")
    print()
    
    # Find user
    user = users_collection.find_one({"email": test_email})
    
    if not user:
        print("❌ User not found in database!")
        print("\nTrying to find any pmc_admin users...")
        all_admins = list(users_collection.find({"role": "pmc_admin"}))
        if all_admins:
            print(f"Found {len(all_admins)} PMC admin(s):")
            for admin in all_admins:
                print(f"  - Email: '{admin['email']}'")
                print(f"    Name: {admin['name']}")
        else:
            print("No PMC admins found in database!")
        return
    
    print("✅ User found in database:")
    print(f"  Name: {user['name']}")
    print(f"  Email: {user['email']}")
    print(f"  Role: {user['role']}")
    print(f"  Status: {user['status']}")
    print()
    
    # Check password
    if check_password_hash(user['password'], test_password):
        print("✅ Password verification SUCCESSFUL!")
        print("\n🎉 Login should work with these credentials:")
        print(f"   Email: {test_email}")
        print(f"   Password: {test_password}")
    else:
        print("❌ Password verification FAILED!")
        print("\nTrying common variations...")
        
        variations = [
            "PMCAdmin@2024",
            "pmcadmin@2024",
            "PMCadmin@2024",
            "Pmcadmin@2024"
        ]
        
        for pwd in variations:
            if check_password_hash(user['password'], pwd):
                print(f"✅ Found working password: '{pwd}'")
                return
        
        print("❌ None of the variations worked")

if __name__ == "__main__":
    test_login()

