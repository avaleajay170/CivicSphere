# 🔧 PMC Admin Login Troubleshooting

## ✅ VERIFIED: Database & API are Working Correctly!

All tests confirm the PMC admin account exists and the login API works:

- ✅ PMC admin exists in MongoDB `civicsphere.users` collection
- ✅ Password hash verification successful
- ✅ Login API endpoint returns 200 OK
- ✅ Session creation working

---

## 🔑 EXACT CREDENTIALS (Copy-Paste These)

```
Email:    admin@pmc.gov.in
Password: PMCAdmin@2024
```

**⚠️ IMPORTANT: Copy these EXACTLY - no extra spaces!**

---

## 🐛 Common Issues & Solutions

### Issue 1: Extra Spaces
**Problem:** Accidentally adding spaces before/after email or password

**Solution:** 
- Copy the credentials directly from here
- Don't type them manually
- Check for spaces at the end

**Test in Browser Console:**
```javascript
// Open browser DevTools (F12) and paste this:
fetch('/login', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    email: "admin@pmc.gov.in",
    password: "PMCAdmin@2024"
  })
})
.then(r => r.json())
.then(console.log)

// Should return: {"message": "Login successful", "user": {...}}
```

---

### Issue 2: Browser Cache
**Problem:** Old session data interfering

**Solution:**
1. Clear browser cache and cookies
2. Open an Incognito/Private window
3. Try login again

**Or clear session manually:**
```javascript
// In browser console:
fetch('/logout', {method: 'POST'})
  .then(() => location.reload())
```

---

### Issue 3: Case Sensitivity
**Problem:** Email or password typed with wrong case

**Solution:** Use EXACT credentials:
- Email: `admin@pmc.gov.in` (all lowercase)
- Password: `PMCAdmin@2024` (exact case: PMC, Admin, @, 2024)

---

### Issue 4: Browser Autofill
**Problem:** Browser autofilling wrong credentials

**Solution:**
1. Clear the email and password fields completely
2. Manually type or paste the exact credentials
3. Don't use browser's saved passwords

---

## 🧪 Step-by-Step Login Test

### Step 1: Open Login Page
```
http://127.0.0.1:5000/login
```

### Step 2: Open Browser DevTools
- Press `F12` or `Ctrl+Shift+I`
- Go to **Console** tab

### Step 3: Test API Directly
Paste this in console:
```javascript
fetch('/login', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  credentials: 'include',
  body: JSON.stringify({
    email: "admin@pmc.gov.in",
    password: "PMCAdmin@2024"
  })
})
.then(r => r.json())
.then(data => {
  console.log('Response:', data);
  if (data.message === "Login successful") {
    console.log('✅ Login works! Redirecting...');
    window.location.href = '/pmc-dashboard';
  } else {
    console.log('❌ Login failed:', data.error);
  }
})
```

**Expected Output:**
```
Response: {
  message: "Login successful",
  user: {
    id: "698c6c1423deab6658f7d436",
    name: "PMC Administrator",
    email: "admin@pmc.gov.in",
    role: "pmc_admin",
    constituency: null
  }
}
✅ Login works! Redirecting...
```

---

## 🔍 Verify Database

Run this to confirm PMC admin exists:

```bash
python verify_pmc_admin.py
```

**Expected Output:**
```
✅ PMC Admin found in database:
   Name: PMC Administrator
   Email: admin@pmc.gov.in
   Role: pmc_admin
   Status: active
   User ID: 698c6c1423deab6658f7d436

✅ Password verification successful!
   Test password 'PMCAdmin@2024' matches hash
```

---

## 🔄 If Still Not Working: Recreate PMC Admin

### Step 1: Delete Existing Admin
```python
python -c "from mongo_config import users_collection; users_collection.delete_one({'role': 'pmc_admin'}); print('Deleted')"
```

### Step 2: Create New Admin
```bash
python seed_pmc_admin.py
```

### Step 3: Verify
```bash
python verify_pmc_admin.py
```

### Step 4: Test Login
```bash
python test_login_api.py
```

---

## 📋 Alternative: Create Custom PMC Admin

If you want different credentials, create your own:

```python
from mongo_config import users_collection
from werkzeug.security import generate_password_hash
from datetime import datetime

# Delete old admin
users_collection.delete_one({"role": "pmc_admin"})

# Create new admin with YOUR credentials
users_collection.insert_one({
    "name": "PMC Administrator",
    "email": "youremail@pmc.gov.in",  # Change this
    "password": generate_password_hash("YourPassword123!"),  # Change this
    "role": "pmc_admin",
    "status": "active",
    "created_at": datetime.utcnow()
})

print("✅ Custom PMC admin created!")
```

---

## 🎯 Quick Copy-Paste Login

**Method 1: Use Browser Console**
```javascript
// Paste this in browser console at http://127.0.0.1:5000/login
document.querySelector('input[type="email"]').value = "admin@pmc.gov.in";
document.querySelector('input[type="password"]').value = "PMCAdmin@2024";
document.querySelector('form').submit();
```

**Method 2: Direct API Call**
```javascript
// Paste this anywhere on the site
fetch('/login', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  credentials: 'include',
  body: JSON.stringify({
    email: "admin@pmc.gov.in",
    password: "PMCAdmin@2024"
  })
})
.then(r => r.json())
.then(data => {
  if (data.message === "Login successful") {
    window.location.href = '/pmc-dashboard';
  } else {
    alert('Login failed: ' + data.error);
  }
})
```

---

## ✅ Verification Checklist

Run these commands to verify everything:

```bash
# 1. Verify PMC admin exists
python verify_pmc_admin.py

# 2. Test login API
python test_login_api.py

# 3. Check Flask server is running
# Should see: "Running on http://127.0.0.1:5000"
```

All should show ✅ success messages.

---

## 📞 Still Having Issues?

If login still fails after all these steps:

1. **Check Flask server logs** - Look for error messages in the terminal where you ran `python app.py`

2. **Check browser Network tab** - See what the actual request/response is

3. **Try a different browser** - Chrome, Firefox, Edge

4. **Restart Flask server** - Press Ctrl+C and run `python app.py` again

---

## 🎉 Summary

**The PMC admin account IS working!** All backend tests pass.

**Credentials (copy exactly):**
```
Email:    admin@pmc.gov.in
Password: PMCAdmin@2024
```

**If browser login fails, use the console method above to login directly.**

