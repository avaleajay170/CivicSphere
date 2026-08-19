"""Quick check if python-dotenv is installed"""
try:
    import dotenv
    print("✅ python-dotenv is installed")
    print(f"   Version: {dotenv.__version__}")
except ImportError:
    print("❌ python-dotenv is NOT installed")
    print("   Run: pip install python-dotenv")

