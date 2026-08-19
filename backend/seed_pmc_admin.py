from mongo_config import users_collection
from werkzeug.security import generate_password_hash
from datetime import datetime

def create_pmc_admin():
    # Check if PMC admin already exists
    existing = users_collection.find_one({"role": "pmc_admin"})
    if existing:
        print("⚠️  PMC Admin already exists:")
        print(f"   Email: {existing['email']}")
        print(f"   Name: {existing['name']}")
        return

    # Create PMC admin
    pmc_admin = {
        "name": "PMC Administrator",
        "email": "admin@pmc.gov.in",
        "password": generate_password_hash("PMCAdmin@2024"),
        "role": "pmc_admin",
        "status": "active",
        "created_at": datetime.utcnow()
    }

    result = users_collection.insert_one(pmc_admin)
    
    print("✅ PMC Administrator created successfully!")
    print(f"   Email: admin@pmc.gov.in")
    print(f"   Password: PMCAdmin@2024")
    print(f"   User ID: {result.inserted_id}")
    print("\n⚠️  IMPORTANT: Change the password after first login!")

if __name__ == "__main__":
    create_pmc_admin()

