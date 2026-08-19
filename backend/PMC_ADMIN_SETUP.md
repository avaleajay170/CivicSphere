# 🔐 PMC Administrator Setup Guide

## ✅ Setup Complete

PMC Administrator account has been created successfully in the `civicsphere` database.

---

## 📋 PMC Admin Credentials

| Field | Value |
|-------|-------|
| **Email** | `admin@pmc.gov.in` |
| **Password** | `PMCAdmin@2024` |
| **Role** | `pmc_admin` |
| **Status** | `active` |

⚠️ **IMPORTANT:** Change the password after first login!

---

## 🔑 Login Instructions

### Step 1: Access Login Page
```
http://127.0.0.1:5000/login
```

### Step 2: Enter Credentials
```
Email: admin@pmc.gov.in
Password: PMCAdmin@2024
```

### Step 3: Automatic Redirect
After successful login, you will be automatically redirected to:
```
http://127.0.0.1:5000/pmc-dashboard
```

---

## 🛡️ Security Features

### Password Security
- ✅ Password hashed using Werkzeug `generate_password_hash()`
- ✅ Plain-text password never stored in database
- ✅ Secure password verification using `check_password_hash()`

### Session Security
- ✅ Secure session-based authentication
- ✅ HttpOnly cookies (prevents XSS)
- ✅ SameSite=Lax (prevents CSRF)
- ✅ 24-hour session lifetime
- ✅ Role-based access control

### Route Protection
- ✅ `/pmc-dashboard` requires `pmc_admin` role
- ✅ Unauthorized access redirects to login
- ✅ Session validation on every request

---

## 🔄 Role-Based Redirect Logic

The login system automatically redirects users based on their role:

```javascript
// Frontend (login.html)
if (role === "citizen") {
    window.location.href = "/citizen-dashboard";
} else if (role === "ward_admin") {
    window.location.href = "/ward-dashboard";
} else if (role === "pmc_admin") {
    window.location.href = "/pmc-dashboard";
}
```

```python
# Backend (app.py)
@app.route("/pmc-dashboard")
def pmc_dashboard():
    if 'user_id' not in session or session.get('role') != 'pmc_admin':
        return redirect(url_for('login_page'))
    return render_template("pmc_dashboard.html")
```

---

## 📊 Database Verification

### Check PMC Admin in MongoDB

```javascript
// Connect to MongoDB
use civicsphere

// Find PMC admin
db.users.findOne({role: "pmc_admin"})

// Expected output:
{
  "_id": ObjectId("..."),
  "name": "PMC Administrator",
  "email": "admin@pmc.gov.in",
  "password": "scrypt:...",  // Hashed password
  "role": "pmc_admin",
  "status": "active",
  "created_at": ISODate("...")
}
```

### Verify Password is Hashed

```javascript
// Check password field
db.users.findOne({role: "pmc_admin"}).password

// Should start with "scrypt:" or "pbkdf2:"
// Should NOT be "PMCAdmin@2024" (plain text)
```

---

## 🔧 Re-running the Setup Script

If you need to recreate the PMC admin:

```bash
# Delete existing PMC admin
python
>>> from mongo_config import users_collection
>>> users_collection.delete_one({"role": "pmc_admin"})
>>> exit()

# Run setup script again
python seed_pmc_admin.py
```

The script automatically checks for existing PMC admin and prevents duplicates:

```python
existing = users_collection.find_one({"role": "pmc_admin"})
if existing:
    print("⚠️  PMC Admin already exists")
    return
```

---

## 🧪 Testing PMC Admin Login

### Test 1: Login
```bash
# Navigate to: http://127.0.0.1:5000/login
# Enter: admin@pmc.gov.in / PMCAdmin@2024
# Expected: Redirect to /pmc-dashboard
```

### Test 2: Session Verification
```javascript
// In browser console after login:
fetch('/api/current-user', {credentials: 'include'})
  .then(r => r.json())
  .then(console.log)

// Expected output:
{
  "id": "...",
  "name": "PMC Administrator",
  "email": "admin@pmc.gov.in",
  "role": "pmc_admin",
  "status": "active"
}
```

### Test 3: Access Control
```bash
# Try accessing citizen dashboard as PMC admin
# Navigate to: http://127.0.0.1:5000/citizen-dashboard
# Expected: Redirect to /login (wrong role)
```

---

## 🔐 Change Password (After First Login)

To change the PMC admin password:

```python
from mongo_config import users_collection
from werkzeug.security import generate_password_hash
from bson import ObjectId

# Update password
users_collection.update_one(
    {"email": "admin@pmc.gov.in"},
    {"$set": {"password": generate_password_hash("YourNewSecurePassword123!")}}
)

print("✅ Password updated successfully")
```

Or create a password change endpoint in `app.py`:

```python
@app.route("/api/change-password", methods=["POST"])
def change_password():
    if 'user_id' not in session:
        return jsonify({"error": "Authentication required"}), 401
    
    data = request.json
    old_password = data.get("old_password")
    new_password = data.get("new_password")
    
    user = users_collection.find_one({"_id": ObjectId(session['user_id'])})
    
    if not check_password_hash(user["password"], old_password):
        return jsonify({"error": "Incorrect current password"}), 401
    
    users_collection.update_one(
        {"_id": ObjectId(session['user_id'])},
        {"$set": {"password": generate_password_hash(new_password)}}
    )
    
    return jsonify({"message": "Password changed successfully"}), 200
```

---

## 📝 Summary

✅ **PMC Admin Created:**
- Email: `admin@pmc.gov.in`
- Password: `PMCAdmin@2024` (hashed in database)
- Role: `pmc_admin`
- Database: `civicsphere`
- Collection: `users`

✅ **Security Implemented:**
- Password hashing with Werkzeug
- Session-based authentication
- Role-based access control
- Protected routes

✅ **Login Flow:**
1. User enters credentials at `/login`
2. Backend verifies password hash
3. Session created with user data
4. Automatic redirect based on role:
   - `citizen` → `/citizen-dashboard`
   - `ward_admin` → `/ward-dashboard`
   - `pmc_admin` → `/pmc-dashboard`

✅ **Files Created:**
- `seed_pmc_admin.py` - One-time setup script
- `PMC_ADMIN_SETUP.md` - This documentation

---

**The PMC Administrator account is ready to use!** 🎉

