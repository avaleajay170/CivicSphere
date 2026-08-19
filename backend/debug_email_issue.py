"""
Email Notification Debugging Script
Run this to diagnose why email was not sent for resolved complaint
"""

from mongo_config import users_collection, complaints_collection
from email_service import send_complaint_resolved_email, test_email_configuration
from bson import ObjectId
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    print("=" * 70)
    print("🔍 EMAIL NOTIFICATION DEBUGGING TOOL")
    print("=" * 70)
    print()
    
    # Step 1: Check email configuration
    print("STEP 1: Checking Email Configuration")
    print("-" * 70)
    
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")
    
    print(f"✓ SENDER_EMAIL: {sender_email}")
    print(f"✓ SENDER_PASSWORD: {'*' * len(sender_password) if sender_password else 'NOT SET'}")
    print(f"✓ SMTP_SERVER: {os.getenv('SMTP_SERVER', 'smtp.gmail.com')}")
    print(f"✓ SMTP_PORT: {os.getenv('SMTP_PORT', '587')}")
    print()
    
    if not sender_email or sender_email == "your_email@gmail.com":
        print("❌ ERROR: SENDER_EMAIL not configured properly")
        return
    
    if not sender_password or sender_password == "your_app_password_here":
        print("❌ ERROR: SENDER_PASSWORD not configured properly")
        return
    
    # Step 2: Find the citizen user
    print("STEP 2: Checking Citizen Account")
    print("-" * 70)
    
    citizen_email = input("Enter citizen's email address (e.g., avaleajay170@gmail.com): ").strip()
    
    citizen = users_collection.find_one({"email": citizen_email})
    
    if not citizen:
        print(f"❌ ERROR: No user found with email: {citizen_email}")
        print()
        print("Available users in database:")
        for user in users_collection.find({}, {"name": 1, "email": 1, "role": 1}):
            print(f"  - {user.get('name')} ({user.get('email')}) - Role: {user.get('role')}")
        return
    
    print(f"✓ Citizen found:")
    print(f"  - Name: {citizen.get('name')}")
    print(f"  - Email: {citizen.get('email')}")
    print(f"  - User ID: {citizen.get('_id')}")
    print(f"  - Role: {citizen.get('role')}")
    print()
    
    citizen_id = str(citizen.get('_id'))
    
    # Step 3: Find complaints by this citizen
    print("STEP 3: Checking Citizen's Complaints")
    print("-" * 70)
    
    complaints = list(complaints_collection.find({"reported_by": citizen_id}).sort("created_at", -1))
    
    if not complaints:
        print(f"❌ ERROR: No complaints found for user_id: {citizen_id}")
        print()
        print("Checking if reported_by field uses different format...")
        
        # Try with ObjectId
        complaints_obj = list(complaints_collection.find({"reported_by": ObjectId(citizen_id)}).sort("created_at", -1))
        if complaints_obj:
            print(f"✓ Found {len(complaints_obj)} complaints using ObjectId format")
            complaints = complaints_obj
        else:
            print("❌ No complaints found with either string or ObjectId format")
            return
    
    print(f"✓ Found {len(complaints)} complaint(s):")
    print()
    
    for idx, c in enumerate(complaints, 1):
        print(f"  Complaint #{idx}:")
        print(f"    - ID: {c.get('_id')}")
        print(f"    - Category: {c.get('category')}")
        print(f"    - Description: {c.get('description', '')[:50]}...")
        print(f"    - Status: {c.get('status')}")
        print(f"    - Created: {c.get('created_at')}")
        print(f"    - Email Sent: {c.get('email_notification_sent', 'Not set')}")
        if c.get('email_sent_at'):
            print(f"    - Email Sent At: {c.get('email_sent_at')}")
        print()
    
    # Step 4: Check resolved complaints
    print("STEP 4: Checking Resolved Complaints")
    print("-" * 70)
    
    resolved_complaints = [c for c in complaints if c.get('status') == 'resolved']
    
    if not resolved_complaints:
        print("⚠️ No resolved complaints found")
        print("   This means the complaint status was not updated to 'resolved'")
        return
    
    print(f"✓ Found {len(resolved_complaints)} resolved complaint(s)")
    print()
    
    for c in resolved_complaints:
        print(f"  Complaint ID: {c.get('_id')}")
        print(f"  - Status: {c.get('status')}")
        print(f"  - Resolved At: {c.get('resolved_at', 'Not set')}")
        print(f"  - Email Notification Sent: {c.get('email_notification_sent', 'Not set')}")
        print(f"  - Email Sent At: {c.get('email_sent_at', 'Not set')}")
        print()
    
    # Step 5: Test email sending
    print("STEP 5: Testing Email Configuration")
    print("-" * 70)
    
    test_choice = input("Do you want to test sending an email now? (yes/no): ").strip().lower()
    
    if test_choice == 'yes':
        print()
        print("Testing email configuration...")
        success = test_email_configuration()
        
        if success:
            print()
            print("✅ Email configuration is working!")
            print(f"   Check inbox: {sender_email}")
            print()
            
            # Offer to send test email to citizen
            send_test = input(f"Send test complaint resolution email to {citizen_email}? (yes/no): ").strip().lower()
            
            if send_test == 'yes' and resolved_complaints:
                c = resolved_complaints[0]
                print()
                print(f"Sending test email for complaint {c.get('_id')}...")
                
                email_sent = send_complaint_resolved_email(
                    recipient_email=citizen_email,
                    complaint_id=str(c.get('_id')),
                    category=c.get('category', 'General'),
                    description=c.get('description', ''),
                    resolution_date=c.get('resolved_at', datetime.utcnow())
                )
                
                if email_sent:
                    print(f"✅ Test email sent successfully to {citizen_email}")
                    print("   Check the inbox (and spam folder)")
                else:
                    print(f"❌ Failed to send test email")
        else:
            print()
            print("❌ Email configuration test failed")
            print("   Please check:")
            print("   1. SENDER_EMAIL is correct")
            print("   2. SENDER_PASSWORD is a valid Gmail App Password")
            print("   3. 2-Factor Authentication is enabled on Gmail")
            print("   4. Internet connection is working")
    
    print()
    print("=" * 70)
    print("DEBUGGING COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    main()

