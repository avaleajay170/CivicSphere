# 📧 Email Notification System - Implementation Guide

## Overview

The CivicSphere platform now includes an automated email notification system that sends professional emails to citizens when their complaints are resolved.

---

## ✨ Features

✅ **Automatic Email Trigger** - Emails sent ONLY when status changes to "Resolved"  
✅ **Citizen Email Lookup** - Fetches email from database using complaint ID  
✅ **Professional Email Template** - HTML email with PMC branding  
✅ **Secure Credentials** - Email credentials stored in environment variables  
✅ **Error Handling** - Application continues even if email fails  
✅ **Modular Design** - Separate `email_service.py` module  
✅ **Bulk Update Support** - Works with both single and bulk status updates  

---

## 📁 Files Created/Modified

### New Files:
1. **`email_service.py`** - Email service module with all email functions
2. **`test_email.py`** - Test script to verify email configuration
3. **`EMAIL_NOTIFICATION_GUIDE.md`** - This documentation file

### Modified Files:
1. **`app.py`** - Updated `/api/complaint/update` and `/api/pmc/bulk-update` endpoints
2. **`.env`** - Added email configuration variables

---

## 🔧 Setup Instructions

### Step 1: Configure Email Credentials

Edit the `.env` file and add your email credentials:

```env
# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password_here
SENDER_NAME=Pune Municipal Corporation
```

### Step 2: Generate Gmail App Password (for Gmail users)

1. **Enable 2-Factor Authentication**
   - Go to: https://myaccount.google.com/security
   - Enable 2-Step Verification

2. **Generate App Password**
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and "Windows Computer" (or Other)
   - Click "Generate"
   - Copy the 16-character password

3. **Update .env file**
   ```env
   SENDER_EMAIL=your_email@gmail.com
   SENDER_PASSWORD=abcd efgh ijkl mnop  # 16-character app password
   ```

### Step 3: Test Email Configuration

Run the test script:

```powershell
cd "C:\Users\oshan\Desktop\CivicSphere ZIP\CivicSphere\CivicSphere\backend"
python test_email.py
```

Expected output:
```
✅ Email credentials found
✅ Test email sent successfully!
✅ Sample complaint resolution email sent successfully!
🎉 EMAIL CONFIGURATION IS WORKING CORRECTLY!
```

---

## 🚀 How It Works

### Workflow Diagram

```
1. Admin updates complaint status to "Resolved"
   ↓
2. Backend checks if status changed from non-resolved to resolved
   ↓
3. Fetch citizen's email from database using complaint.reported_by
   ↓
4. Call send_complaint_resolved_email() function
   ↓
5. Send professional HTML email via SMTP
   ↓
6. Mark email_notification_sent = True in database
   ↓
7. Return success response (even if email fails)
```

### Code Flow

**Single Update (`/api/complaint/update`):**
```python
# Check if status changed to resolved
if new_status == "resolved" and previous_status != "resolved":
    # Fetch citizen email
    citizen = users_collection.find_one({"_id": ObjectId(reported_by_user_id)})
    
    # Send email
    send_complaint_resolved_email(
        recipient_email=citizen_email,
        complaint_id=complaint_id_str,
        category=category,
        description=description
    )
```

**Bulk Update (`/api/pmc/bulk-update`):**
```python
# For each complaint being updated to resolved
for complaint in complaints_to_update:
    if complaint.get("status") != "resolved":
        # Send email to each citizen
        send_complaint_resolved_email(...)
```

---

## 📧 Email Template

### Subject Line
```
Complaint Resolved – Civic Support System
```

### Email Content
- **Header**: PMC logo and branding (maroon gradient)
- **Success Badge**: Green "COMPLAINT RESOLVED" badge
- **Complaint Details**: ID, Category, Description, Resolution Date
- **Professional Message**: Thank you note and contact information
- **Footer**: Copyright and automated notification disclaimer

### Sample Email Preview
```
┌─────────────────────────────────────────┐
│  🏛️ Pune Municipal Corporation         │
│     Civic Support System                │
├─────────────────────────────────────────┤
│                                         │
│  ✅ COMPLAINT RESOLVED                  │
│                                         │
│  Dear Citizen,                          │
│                                         │
│  We are pleased to inform you that     │
│  your complaint has been successfully   │
│  resolved by our team.                  │
│                                         │
│  ┌───────────────────────────────────┐ │
│  │ Complaint ID: 67abc123def456      │ │
│  │ Category: Pothole                 │ │
│  │ Resolution Date: 12 Feb 2026      │ │
│  │ Status: RESOLVED                  │ │
│  └───────────────────────────────────┘ │
│                                         │
│  Thank you for using CivicSphere!       │
│                                         │
└─────────────────────────────────────────┘
```

---

## 🔒 Security Features

1. **Environment Variables** - No hardcoded passwords in code
2. **App Passwords** - Uses Gmail App Passwords (not regular password)
3. **TLS Encryption** - SMTP connection secured with STARTTLS
4. **Error Logging** - Errors logged but credentials never exposed
5. **Graceful Failure** - Application continues if email fails

---

## ⚠️ Important Notes

### Email Sending Conditions

✅ **Email WILL be sent when:**
- Status changes from `pending` → `resolved`
- Status changes from `in_progress` → `resolved`
- Status changes from `escalated` → `resolved`

❌ **Email will NOT be sent when:**
- Status changes to `pending`
- Status changes to `in_progress`
- Status changes to `escalated`
- Status is already `resolved` (no duplicate emails)
- Citizen email not found in database
- Email credentials not configured

### Error Handling

If email sending fails:
- ✅ Complaint status is still updated successfully
- ✅ Application continues running normally
- ⚠️ Error is logged to console
- ⚠️ `email_notification_sent` field set to `False`

---

## 🧪 Testing

### Test Checklist

- [ ] Configure email credentials in `.env`
- [ ] Run `python test_email.py`
- [ ] Verify test email received
- [ ] Create a test complaint as citizen
- [ ] Update complaint status to "Resolved" as admin
- [ ] Check citizen's email inbox
- [ ] Verify email contains correct complaint details

---

## 📊 Database Fields Added

New fields added to complaints collection:

```javascript
{
  "resolved_at": ISODate("2026-02-12T10:30:00Z"),  // Timestamp when resolved
  "email_notification_sent": true,                  // Email sent successfully
  "email_sent_at": ISODate("2026-02-12T10:30:05Z") // When email was sent
}
```

---

## 🛠️ Troubleshooting

### Issue: "SMTP Authentication failed"
**Solution:** 
- Use App Password, not regular password
- Enable 2-Factor Authentication first
- Generate new App Password from Google Account settings

### Issue: "Email credentials not configured"
**Solution:**
- Check `.env` file exists in backend folder
- Verify `SENDER_EMAIL` and `SENDER_PASSWORD` are set
- Remove quotes around values in `.env`

### Issue: "Connection refused"
**Solution:**
- Check internet connection
- Verify SMTP server and port are correct
- For Gmail: `smtp.gmail.com:587`

### Issue: "Email not received"
**Solution:**
- Check spam/junk folder
- Verify citizen's email exists in database
- Check console logs for error messages
- Run `python test_email.py` to test configuration

---

## 📞 Support

For issues or questions:
1. Check console logs for detailed error messages
2. Run `python test_email.py` to diagnose configuration issues
3. Verify email credentials are correct
4. Check citizen's email address in database

---

**Implementation Date:** February 12, 2026  
**Version:** 1.0  
**Status:** ✅ Production Ready

