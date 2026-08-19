"""
Test script to verify Gemini chatbot integration
Run this to diagnose issues with the chatbot
"""

import os
from dotenv import load_dotenv

print("=" * 60)
print("GEMINI CHATBOT DIAGNOSTIC TEST")
print("=" * 60)

# Step 1: Test dotenv loading
print("\n[1] Testing python-dotenv...")
try:
    load_dotenv()
    print("✅ load_dotenv() executed successfully")
except Exception as e:
    print(f"❌ Failed to load dotenv: {e}")
    exit(1)

# Step 2: Check if .env file exists
print("\n[2] Checking .env file...")
if os.path.exists(".env"):
    print("✅ .env file found in current directory")
    with open(".env", "r") as f:
        lines = f.readlines()
        for line in lines:
            if "GEMINI_API_KEY" in line and not line.strip().startswith("#"):
                print(f"✅ Found GEMINI_API_KEY line: {line.strip()[:50]}...")
else:
    print("❌ .env file NOT found!")
    exit(1)

# Step 3: Test environment variable loading
print("\n[3] Testing environment variable loading...")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
if GEMINI_API_KEY:
    print(f"✅ GEMINI_API_KEY loaded: {GEMINI_API_KEY[:15]}...{GEMINI_API_KEY[-4:]}")
    print(f"   Length: {len(GEMINI_API_KEY)} characters")
else:
    print("❌ GEMINI_API_KEY is empty!")
    print(f"   Raw value: '{os.getenv('GEMINI_API_KEY', 'NOT_FOUND')}'")
    exit(1)

# Step 4: Test Google Gemini imports
print("\n[4] Testing Google Gemini imports...")
try:
    from google import genai
    print("✅ Successfully imported: from google import genai")
except ImportError as e:
    print(f"❌ Failed to import genai: {e}")
    exit(1)

try:
    from google.genai import types
    print("✅ Successfully imported: from google.genai import types")
except ImportError as e:
    print(f"❌ Failed to import types: {e}")
    exit(1)

# Step 5: Test Gemini client initialization
print("\n[5] Testing Gemini client initialization...")
try:
    client = genai.Client(api_key=GEMINI_API_KEY)
    print("✅ Gemini client initialized successfully")
except Exception as e:
    print(f"❌ Failed to initialize Gemini client: {e}")
    exit(1)

# Step 6: Test simple API call
print("\n[6] Testing Gemini API call...")
try:
    # Correct syntax: use text= keyword argument
    # Use gemini-2.5-flash (stable model)
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=types.Part.from_text(text="Say 'Hello, CivicSphere!' in one sentence.")
    )
    print("✅ API call successful!")
    print(f"   Response: {response.text.strip()}")
except Exception as e:
    print(f"❌ API call failed: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# Success!
print("\n" + "=" * 60)
print("✅ ALL TESTS PASSED!")
print("=" * 60)
print("\nThe Gemini chatbot integration is working correctly.")
print("If the chatbot still fails in the app, the issue is in the")
print("Flask endpoint logic, not the Gemini API connection.")
print("=" * 60)

