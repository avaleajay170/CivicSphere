"""
List available Gemini models
"""
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("❌ GEMINI_API_KEY not found in environment")
    exit(1)

print(f"✅ Using API key: {api_key[:20]}...")

# Create client
client = genai.Client(api_key=api_key)

print("\n" + "="*60)
print("AVAILABLE GEMINI MODELS")
print("="*60)

try:
    models = client.models.list()
    for model in models:
        print(f"\n📦 Model: {model.name}")
        if hasattr(model, 'display_name'):
            print(f"   Display Name: {model.display_name}")
        if hasattr(model, 'description'):
            print(f"   Description: {model.description}")
        if hasattr(model, 'supported_generation_methods'):
            print(f"   Supported Methods: {model.supported_generation_methods}")
except Exception as e:
    print(f"❌ Error listing models: {e}")
    import traceback
    traceback.print_exc()

