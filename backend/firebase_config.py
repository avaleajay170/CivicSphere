import firebase_admin
from firebase_admin import credentials, firestore
import os

# Get absolute path of current directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Build full path to service account key
SERVICE_ACCOUNT_PATH = os.path.join(BASE_DIR, "serviceAccountKey.json")

cred = credentials.Certificate(SERVICE_ACCOUNT_PATH)
firebase_admin.initialize_app(cred)

db = firestore.client()
