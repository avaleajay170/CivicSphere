# 🧪 Testing Guide: Session Management & Authentication Fixes

## 🎯 Quick Test Plan

### ✅ Test 1: User Registration & Login Flow

#### Step 1: Register a New Citizen
```bash
# Open browser to: http://127.0.0.1:5000/signup

# Fill in the form:
Name: Test User
Email: testuser@example.com
Password: Test@123
Role: Citizen (auto-selected)

# Click "Register"
```

**Expected Result:**
- ✅ Success message: "Citizen registered successfully"
- ✅ User document created in MongoDB `users` collection
- ✅ Password is hashed (not plain text)

**Verify in MongoDB:**
```javascript
use civicsphere
db.users.findOne({email: "testuser@example.com"})
// Should show hashed password, not "Test@123"
```

---

#### Step 2: Login with New Account
```bash
# Navigate to: http://127.0.0.1:5000/login

# Enter credentials:
Email: testuser@example.com
Password: Test@123

# Click "Login"
```

**Expected Result:**
- ✅ Redirected to `/citizen-dashboard`
- ✅ Session cookie created (check DevTools → Application → Cookies)
- ✅ Session contains: user_id, name, email, role

**Verify Session in Browser DevTools:**
```javascript
// Open Console and run:
fetch('/api/current-user', {credentials: 'include'})
  .then(r => r.json())
  .then(console.log)

// Should return:
{
  "id": "...",
  "name": "Test User",
  "email": "testuser@example.com",
  "role": "citizen",
  "status": "active"
}
```

---

### ✅ Test 2: Complaint Submission with Session

#### Step 1: Submit a Complaint
```bash
# While logged in, navigate to: http://127.0.0.1:5000/report

# Fill in the form:
Category: Pothole
Description: Large pothole on FC Road causing accidents
Constituency: Kothrud Assembly Constituency
Location: Use current location or enter manually
  - Latitude: 18.5204
  - Longitude: 73.8567
Photo: Take a photo with camera

# Click "Submit Complaint"
```

**Expected Result:**
- ✅ Success message with complaint ID
- ✅ AI classification results displayed
- ✅ Complaint saved to MongoDB with `reported_by` = session user_id

**Verify in MongoDB:**
```javascript
use civicsphere
db.complaints.find().sort({created_at: -1}).limit(1).pretty()

// Check that "reported_by" matches your user_id from session
// NOT null, NOT undefined, NOT from request body
```

---

#### Step 2: View Your Complaints
```bash
# Navigate to: http://127.0.0.1:5000/citizen-dashboard
```

**Expected Result:**
- ✅ Dashboard shows your submitted complaint
- ✅ Displays: category, description, status, priority, department
- ✅ Shows AI classification data (priority badge, confidence score)

**Test API Directly:**
```javascript
// In browser console (replace USER_ID with your actual user_id):
const userId = 'YOUR_USER_ID_HERE';
fetch(`/api/citizen/complaints/${userId}`, {credentials: 'include'})
  .then(r => r.json())
  .then(console.log)

// Should return array with your complaints
```

---

### ✅ Test 3: Data Isolation & Security

#### Step 1: Create Second User
```bash
# Logout from first account
# Register another citizen:
Name: Second User
Email: seconduser@example.com
Password: Test@456
```

#### Step 2: Verify Data Isolation
```bash
# Login as Second User
# Navigate to citizen dashboard
```

**Expected Result:**
- ✅ Second User sees EMPTY complaint list (no complaints yet)
- ✅ Second User does NOT see First User's complaints

#### Step 3: Test Unauthorized Access
```javascript
// In browser console, try to access First User's complaints:
const firstUserId = 'FIRST_USER_ID_HERE';
fetch(`/api/citizen/complaints/${firstUserId}`, {credentials: 'include'})
  .then(r => r.json())
  .then(console.log)

// Expected: {"error": "Unauthorized access"} with 403 status
```

---

### ✅ Test 4: Ward Admin Authentication

#### Step 1: Login as Ward Admin
```bash
# Navigate to: http://127.0.0.1:5000/login

# Use pre-seeded credentials:
Email: kothrud.admin@pmc.gov.in
Password: Kothrud@123

# Click "Login"
```

**Expected Result:**
- ✅ Redirected to `/ward-dashboard`
- ✅ Session contains role: "ward_admin"
- ✅ Session contains constituency: "kothrud"

#### Step 2: View Ward Complaints
```bash
# Dashboard should automatically load complaints
```

**Expected Result:**
- ✅ Shows ONLY complaints from Kothrud constituency
- ✅ Does NOT show complaints from other constituencies
- ✅ Displays AI classification fields (priority, department, confidence)

**Test API Directly:**
```javascript
// In browser console (replace ADMIN_ID with your admin user_id):
const adminId = 'YOUR_ADMIN_ID_HERE';
fetch(`/api/ward/complaints/${adminId}`, {credentials: 'include'})
  .then(r => r.json())
  .then(console.log)

// Should return only Kothrud constituency complaints
```

#### Step 3: Test Cross-Admin Access
```javascript
// Try to access another admin's complaints:
const otherAdminId = 'HADAPSAR_ADMIN_ID_HERE';
fetch(`/api/ward/complaints/${otherAdminId}`, {credentials: 'include'})
  .then(r => r.json())
  .then(console.log)

// Expected: {"error": "Unauthorized access"} with 403 status
```

---

### ✅ Test 5: Logout & Session Cleanup

#### Step 1: Logout
```javascript
// In browser console:
fetch('/logout', {
  method: 'POST',
  credentials: 'include'
})
.then(r => r.json())
.then(console.log)

// Expected: {"message": "Logged out successfully"}
```

#### Step 2: Verify Session Cleared
```bash
# Try to access protected route:
# Navigate to: http://127.0.0.1:5000/citizen-dashboard
```

**Expected Result:**
- ✅ Redirected to `/login` page
- ✅ Session cookie deleted (check DevTools)

```javascript
// Try to access API:
fetch('/api/current-user', {credentials: 'include'})
  .then(r => r.json())
  .then(console.log)

// Expected: {"error": "Not authenticated"} with 401 status
```

---

## 🔍 MongoDB Verification Commands

### Check User Registration
```javascript
use civicsphere

// View all users
db.users.find().pretty()

// Check specific user
db.users.findOne({email: "testuser@example.com"})

// Verify password is hashed
db.users.findOne({email: "testuser@example.com"}).password
// Should start with "scrypt:" or "pbkdf2:" NOT plain text
```

### Check Complaint Submission
```javascript
// View all complaints
db.complaints.find().sort({created_at: -1}).pretty()

// Check reported_by field
db.complaints.find({}, {reported_by: 1, description: 1}).pretty()

// Verify reported_by is NOT null
db.complaints.find({reported_by: null}).count()
// Should return 0

// Check AI classification fields
db.complaints.findOne({}, {
  priority: 1,
  department_to_notify: 1,
  confidence_score: 1,
  estimated_days: 1
})
```

### Check Data Isolation
```javascript
// Get user ID
const userId = db.users.findOne({email: "testuser@example.com"})._id.str

// Count their complaints
db.complaints.find({reported_by: userId}).count()

// Verify other users can't see these
const otherUserId = db.users.findOne({email: "seconduser@example.com"})._id.str
db.complaints.find({reported_by: otherUserId}).count()
// Should be different counts
```

---

## ✅ Success Criteria

All tests should pass with these results:

- [x] User registration creates hashed password in MongoDB
- [x] Login creates session with user_id, role, name, email
- [x] Citizen dashboard requires authentication
- [x] Complaint submission uses session user_id (not request data)
- [x] Complaints saved to MongoDB with correct reported_by field
- [x] Citizens see only their own complaints
- [x] Ward admins see only their constituency's complaints
- [x] Unauthorized access returns 403 error
- [x] Logout clears session completely
- [x] Protected routes redirect to login when not authenticated

---

## 🐛 Troubleshooting

### Issue: "Authentication required" error
**Solution:** Make sure you're logged in and session cookie exists

### Issue: Complaints not showing in dashboard
**Solution:** Check MongoDB - verify `reported_by` field matches your user_id

### Issue: Session not persisting
**Solution:** Check browser allows cookies, verify `credentials: 'include'` in fetch calls

### Issue: 403 Unauthorized errors
**Solution:** Verify you're accessing your own data, not another user's

---

## 📊 Expected Database State After Tests

**users collection:**
- 21 ward admins (pre-seeded)
- 2+ citizens (from testing)

**complaints collection:**
- 1+ complaints with `reported_by` field populated
- All complaints have AI classification fields

**constituencies collection:**
- 21 Pune constituencies (pre-seeded)

