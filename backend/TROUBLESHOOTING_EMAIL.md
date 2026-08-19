# 🔍 Email Notification Troubleshooting Guide

## Issue: Email Not Received When Complaint Resolved

### Quick Diagnosis Steps

Run the debugging script:
```powershell
cd "C:\Users\oshan\Desktop\CivicSphere ZIP\CivicSphere\CivicSphere\backend"
python debug_email_issue.py
```

This will automatically check:
1. ✅ Email configuration in `.env`
2. ✅ Citizen account exists in database
3. ✅ Complaints linked to citizen
4. ✅ Complaint status is "resolved"
5. ✅ Email notification tracking fields
6. ✅ Test email sending

---

## Common Issues & Solutions

### 1. ❌ Email Credentials Not Configured

**Symptoms:**
- Console shows: `⚠️ Email credentials not configured in .env file`

**Solution:**
1. Open `.env` file
2. Update `SENDER_EMAIL` and `SENDER_PASSWORD`
3. For Gmail, use App Password (not regular password)

**Generate Gmail App Password:**
1. Go to: https://myaccount.google.com/security
2. Enable 2-Step Verification
3. Go to: https://myaccount.google.com/apppasswords
4. Select "Mail" → Generate
5. Copy 16-character password
6. Update `.env`: `SENDER_PASSWORD=abcdefghijklmnop`

---

### 2. ❌ SMTP Authentication Failed

**Symptoms:**
- Console shows: `❌ SMTP Authentication failed - Check email credentials`

**Causes:**
- Using regular Gmail password instead of App Password
- 2-Factor Authentication not enabled
- Incorrect App Password

**Solution:**
1. Verify 2FA is enabled on Gmail account
2. Generate new App Password
3. Remove spaces from App Password in `.env`
4. Restart Flask application

---

### 3. ❌ Citizen Email Not Found

**Symptoms:**
- Console shows: `⚠️ Citizen email not found for user_id: ...`

**Causes:**
- User registered without email
- Email field is empty in database

**Solution:**
Check MongoDB:
```javascript
use civicsphere
db.users.findOne({email: "avaleajay170@gmail.com"})
```

If email is missing, update:
```javascript
db.users.updateOne(
  {_id: ObjectId("USER_ID_HERE")},
  {$set: {email: "avaleajay170@gmail.com"}}
)
```

---

### 4. ❌ Complaint Not Linked to User

**Symptoms:**
- Console shows: `⚠️ No reported_by user_id found in complaint`

**Causes:**
- Complaint submitted without authentication
- `reported_by` field is null

**Solution:**
Check complaint in MongoDB:
```javascript
db.complaints.findOne({_id: ObjectId("COMPLAINT_ID")})
```

If `reported_by` is null, update:
```javascript
db.complaints.updateOne(
  {_id: ObjectId("COMPLAINT_ID")},
  {$set: {reported_by: "USER_ID_HERE"}}
)
```

---

### 5. ❌ Email Not Triggered (Status Already Resolved)

**Symptoms:**
- No console logs about email
- Complaint status is "resolved"

**Cause:**
- Email only triggers when status CHANGES to "resolved"
- If complaint was already "resolved", email won't send again

**Solution:**
To test, change status back to "pending" then to "resolved":
```javascript
// Change to pending
db.complaints.updateOne(
  {_id: ObjectId("COMPLAINT_ID")},
  {$set: {status: "pending"}}
)

// Then update via dashboard to "resolved"
```

---

## Backend Console Logs to Check

When you resolve a complaint, you should see these logs:

### ✅ Successful Email Send:
```
📧 Status changed to RESOLVED - Triggering email notification
📧 Sending resolution email to: avaleajay170@gmail.com
📧 Connecting to SMTP server: smtp.gmail.com:587
🔐 Logging in as: royalkingkaranja@gmail.com
📤 Sending email to: avaleajay170@gmail.com
✅ Email sent successfully to avaleajay170@gmail.com
✅ Email notification sent successfully to avaleajay170@gmail.com
```

### ❌ Failed Email Send:
```
📧 Status changed to RESOLVED - Triggering email notification
📧 Sending resolution email to: avaleajay170@gmail.com
❌ SMTP Authentication failed - Check email credentials
⚠️ Failed to send email to avaleajay170@gmail.com
```

---

## Manual Testing Steps

### Test 1: Verify Email Configuration
```powershell
python test_email.py
```

Expected output:
```
✅ Email credentials found
✅ Test email sent successfully!
```

### Test 2: Check Database Records

**Check citizen exists:**
```javascript
use civicsphere
db.users.findOne({email: "avaleajay170@gmail.com"})
```

**Check complaint exists:**
```javascript
db.complaints.find({reported_by: "USER_ID_HERE"}).pretty()
```

**Check email tracking:**
```javascript
db.complaints.findOne(
  {_id: ObjectId("COMPLAINT_ID")},
  {email_notification_sent: 1, email_sent_at: 1, resolved_at: 1}
)
```

### Test 3: Send Manual Test Email

Run the debugging script and choose "yes" when prompted to send test email.

---

## Current Configuration Check

Your current `.env` settings:
- **SENDER_EMAIL:** `royalkingkaranja@gmail.com`
- **SENDER_PASSWORD:** `woeu dxgu npdu mrja` (App Password format ✓)
- **SMTP_SERVER:** `smtp.gmail.com`
- **SMTP_PORT:** `587`

This looks correctly configured! ✅

---

## Next Steps

1. **Run the debugging script:**
   ```powershell
   python debug_email_issue.py
   ```

2. **Enter citizen email when prompted:**
   ```
   avaleajay170@gmail.com
   ```

3. **Review the output** to identify the exact issue

4. **Check backend console** for email-related logs when resolving complaint

5. **Verify Gmail inbox** (check spam/junk folders)

---

## If Email Still Not Working

Check these additional items:

1. **Gmail Account Security:**
   - Is 2FA enabled on `royalkingkaranja@gmail.com`?
   - Is the App Password still valid?
   - Try generating a new App Password

2. **Network/Firewall:**
   - Can your server connect to `smtp.gmail.com:587`?
   - Test with: `telnet smtp.gmail.com 587`

3. **Backend Running:**
   - Is Flask application running?
   - Check console for any startup errors

4. **Complaint Status:**
   - Was complaint status actually "pending" or "in_progress" before?
   - Email only sends when status CHANGES to "resolved"

---

## Contact Information

If issue persists after running `debug_email_issue.py`, provide:
1. Complete console output from debugging script
2. Backend console logs when resolving complaint
3. Screenshot of complaint in MongoDB
4. Screenshot of user in MongoDB

