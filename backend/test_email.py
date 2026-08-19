"""
Test Email Configuration
Run this script to test if your email settings are working correctly
"""

from email_service import test_email_configuration, send_complaint_resolved_email
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    print("=" * 60)
    print("📧 EMAIL CONFIGURATION TEST")
    print("=" * 60)
    print()
    
    # Check if email credentials are configured
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")
    
    if not sender_email or sender_email == "your_email@gmail.com":
        print("❌ SENDER_EMAIL not configured in .env file")
        print()
        print("Please update your .env file with:")
        print("  SENDER_EMAIL=your_actual_email@gmail.com")
        print("  SENDER_PASSWORD=your_app_password")
        print()
        print("For Gmail users:")
        print("  1. Enable 2-Factor Authentication")
        print("  2. Generate App Password: https://myaccount.google.com/apppasswords")
        print("  3. Use the 16-character app password (not your regular password)")
        return
    
    if not sender_password or sender_password == "your_app_password_here":
        print("❌ SENDER_PASSWORD not configured in .env file")
        print()
        print("Please update your .env file with your App Password")
        print("For Gmail: https://myaccount.google.com/apppasswords")
        return
    
    print(f"✅ Email credentials found")
    print(f"   Sender: {sender_email}")
    print(f"   Password: {'*' * len(sender_password)}")
    print()
    
    # Test 1: Send test email to sender
    print("=" * 60)
    print("TEST 1: Sending test email to sender address")
    print("=" * 60)
    print()
    
    success = test_email_configuration()
    
    if success:
        print()
        print("✅ Test email sent successfully!")
        print(f"   Check your inbox: {sender_email}")
    else:
        print()
        print("❌ Test email failed!")
        print("   Please check:")
        print("   1. Email credentials are correct")
        print("   2. App Password is used (not regular password)")
        print("   3. 2-Factor Authentication is enabled")
        print("   4. Internet connection is working")
        return
    
    print()
    print("=" * 60)
    print("TEST 2: Sending complaint resolution email (sample)")
    print("=" * 60)
    print()
    
    # Ask user for test email
    test_recipient = input(f"Enter test email address (or press Enter to use {sender_email}): ").strip()
    
    if not test_recipient:
        test_recipient = sender_email
    
    print(f"\n📧 Sending sample complaint resolution email to: {test_recipient}")
    print()
    
    # Send sample complaint resolution email
    success = send_complaint_resolved_email(
        recipient_email=test_recipient,
        complaint_id="TEST123456",
        category="Pothole",
        description="Large pothole on main road causing traffic issues",
        resolution_date=datetime.utcnow()
    )
    
    if success:
        print()
        print("✅ Sample complaint resolution email sent successfully!")
        print(f"   Check inbox: {test_recipient}")
        print()
        print("=" * 60)
        print("🎉 EMAIL CONFIGURATION IS WORKING CORRECTLY!")
        print("=" * 60)
        print()
        print("Your CivicSphere application is now ready to send")
        print("email notifications when complaints are resolved.")
    else:
        print()
        print("❌ Sample email failed!")
        print("   Please check the error messages above")

if __name__ == "__main__":
    main()

