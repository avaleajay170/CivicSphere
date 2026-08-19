from mongo_config import users_collection
from werkzeug.security import check_password_hash

def verify_pmc_admin():
    admin = users_collection.find_one({"role": "pmc_admin"})
    
    if not admin:
        print("❌ PMC Admin not found!")
        return
    
    print("✅ PMC Admin found in database:")
    print(f"   Name: {admin['name']}")
    print(f"   Email: {admin['email']}")
    print(f"   Role: {admin['role']}")
    print(f"   Status: {admin['status']}")
    print(f"   User ID: {admin['_id']}")
    print(f"   Password Hashed: {admin['password'][:30]}...")
    
    # Verify password hash works
    test_password = "PMCAdmin@2024"
    if check_password_hash(admin['password'], test_password):
        print(f"\n✅ Password verification successful!")
        print(f"   Test password '{test_password}' matches hash")
    else:
        print(f"\n❌ Password verification failed!")
    
    print("\n📋 Login Credentials:")
    print(f"   Email: {admin['email']}")
    print(f"   Password: PMCAdmin@2024")
    print(f"   Login URL: http://127.0.0.1:5000/login")

if __name__ == "__main__":
    verify_pmc_admin()

