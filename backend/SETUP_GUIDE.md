# CivicSphere MongoDB + AI Classification Setup Guide

This guide will help you set up CivicSphere with MongoDB and AI-powered complaint classification.

## Prerequisites

1. **MongoDB** - Installed and running locally on port 27017
2. **Python 3.8+** - With pip package manager
3. **Anthropic API Key** - For AI classification (optional, fallback available)

---

## Step 1: Install MongoDB

### Windows:
1. Download MongoDB Community Server from https://www.mongodb.com/try/download/community
2. Install with default settings
3. MongoDB will run automatically as a Windows service on port 27017

### Verify MongoDB is running:
```bash
# Open PowerShell and run:
mongosh
# You should see MongoDB shell connect successfully
```

---

## Step 2: Install Python Dependencies

```bash
# Navigate to the backend directory
cd "CivicSphere\CivicSphere\backend"

# Install required packages
pip install -r requirements.txt
```

---

## Step 3: Configure Environment Variables

1. Copy the `.env.example` file to `.env`:
```bash
copy .env.example .env
```

2. Edit `.env` and add your Anthropic API key:
```
ANTHROPIC_API_KEY=sk-ant-api03-xxxxx
```

**Getting an Anthropic API Key:**
- Visit https://console.anthropic.com/
- Sign up for an account
- Navigate to API Keys section
- Create a new API key
- Copy and paste it into your `.env` file

**Note:** If you don't have an API key, the system will use rule-based classification as a fallback.

---

## Step 4: Seed the Database

Run the seed scripts to populate constituencies and ward admins:

```bash
# Seed constituencies
python seed_constituencies.py

# Seed ward admin accounts
python seed_ward_admins.py
```

**Default Ward Admin Credentials:**
- Email: `{constituency}.admin@pmc.gov.in` (e.g., `kothrud.admin@pmc.gov.in`)
- Password: `{Constituency}@123` (e.g., `Kothrud@123`)

---

## Step 5: Run the Application

```bash
python app.py
```

The server will start on `http://127.0.0.1:5000`

---

## Step 6: Test the System

### 1. **Citizen Registration**
- Navigate to http://127.0.0.1:5000/signup
- Register as a citizen

### 2. **Submit a Complaint**
- Login and go to Report page
- Submit a complaint with description
- The AI will automatically classify it with:
  - Category (Pothole, Garbage, Drainage, etc.)
  - Priority (High, Medium, Low)
  - Department assignment
  - Estimated resolution time

### 3. **Ward Admin Dashboard**
- Login as ward admin (e.g., `kothrud.admin@pmc.gov.in` / `Kothrud@123`)
- View complaints with AI classification
- Click "Re-classify" button to manually trigger AI re-classification

---

## AI Classification Features

### Automatic Classification
When a citizen submits a complaint, the AI analyzes:
- Complaint description
- Location type (if provided)
- Nearby landmarks (if provided)

And returns:
- **Category**: Pothole, Garbage, Drainage, Street Light, Manhole, Other
- **Priority**: High, Medium, Low (based on safety and urgency)
- **Estimated Days**: 1-7 days for resolution
- **Urgency Reason**: Brief explanation of priority assignment
- **Department**: Which PMC department should handle it
- **Confidence Score**: 0.0-1.0 indicating classification confidence

### Manual Re-classification
Ward admins can click the "Re-classify" button to:
- Re-run AI classification on existing complaints
- Update category, priority, and department assignment
- Useful if initial classification was incorrect

---

## MongoDB Collections

The system uses three main collections:

### 1. `users`
- Stores citizen and ward admin accounts
- Indexed on: email, role, constituency

### 2. `complaints`
- Stores all civic complaints
- Includes AI classification fields
- Indexed on: constituency, reported_by, status, sla_deadline

### 3. `constituencies`
- Stores Pune assembly constituencies
- Used for ward assignment

---

## API Endpoints

### Complaint Submission
```
POST /submit-complaint
```
Automatically classifies complaint using AI

### Manual Re-classification
```
POST /api/classify-complaint
Body: { "complaint_id": "..." }
```
Re-classifies an existing complaint

### Ward Complaints
```
GET /api/ward/complaints/<admin_id>
```
Returns complaints with AI classification data

---

## Troubleshooting

### MongoDB Connection Error
```
❌ Failed to connect to MongoDB
```
**Solution:** Ensure MongoDB is running on port 27017

### AI Classification Fallback
```
⚠️ AI classification failed: API key not found
```
**Solution:** Add ANTHROPIC_API_KEY to .env file, or continue using rule-based fallback

### Import Errors
```
ModuleNotFoundError: No module named 'pymongo'
```
**Solution:** Run `pip install -r requirements.txt`

---

## Migration from Firebase

If you have existing Firebase data:

1. Export Firestore data
2. Transform to MongoDB format
3. Import using `mongoimport` or custom script
4. Update document IDs from Firestore format to MongoDB ObjectId

---

## Support

For issues or questions:
- Check MongoDB logs: `C:\Program Files\MongoDB\Server\{version}\log\mongod.log`
- Verify Python packages: `pip list`
- Test MongoDB connection: `mongosh`

---

## Next Steps

1. ✅ Set up MongoDB
2. ✅ Install dependencies
3. ✅ Configure API keys
4. ✅ Seed database
5. ✅ Run application
6. ✅ Test AI classification
7. 🎯 Deploy to production (optional)

