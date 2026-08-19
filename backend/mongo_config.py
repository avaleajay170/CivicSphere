"""
MongoDB Configuration for CivicSphere
Connects to local MongoDB instance and provides database client
"""

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# MongoDB Connection Configuration
MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017")
DATABASE_NAME = "civicsphere"

# Initialize MongoDB client
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    # Test the connection
    client.admin.command('ping')
    print(f"✅ Connected to MongoDB at {MONGO_URI}")
except ConnectionFailure as e:
    print(f"❌ Failed to connect to MongoDB: {e}")
    raise

# Get database instance
db = client[DATABASE_NAME]

# Collection references (for convenience)
users_collection = db["users"]
complaints_collection = db["complaints"]
constituencies_collection = db["constituencies"]

# Create indexes for better query performance
def create_indexes():
    """Create necessary indexes for optimal query performance"""
    try:
        # Users collection indexes
        users_collection.create_index("email", unique=True)
        users_collection.create_index([("role", 1), ("constituency", 1)])
        
        # Complaints collection indexes
        complaints_collection.create_index([("constituency", 1), ("created_at", -1)])
        complaints_collection.create_index([("reported_by", 1), ("created_at", -1)])
        complaints_collection.create_index([("status", 1)])
        complaints_collection.create_index([("sla_deadline", 1)])
        complaints_collection.create_index([("assigned_admin", 1)])
        
        # Constituencies collection indexes
        constituencies_collection.create_index("name", unique=True)
        constituencies_collection.create_index("active")
        
        print("✅ MongoDB indexes created successfully")
    except Exception as e:
        print(f"⚠️ Index creation warning: {e}")

# Initialize indexes on import
create_indexes()

