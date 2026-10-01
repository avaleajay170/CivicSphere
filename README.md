# 🏙️ CivicSphere — AI-Powered Civic Issue Intelligence Platform

<div align="center">

![CivicSphere](https://img.shields.io/badge/CivicSphere-Smart%20City%20Platform-8e2157?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge\&logo=python\&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.2-000000?style=for-the-badge\&logo=flask\&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-Database-47A248?style=for-the-badge\&logo=mongodb\&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-AI-4285F4?style=for-the-badge\&logo=google\&logoColor=white)
![Google Maps](https://img.shields.io/badge/Google%20Maps-Location%20Services-34A853?style=for-the-badge\&logo=googlemaps\&logoColor=white)

### 🏛️ Making Civic Reporting Smarter, Faster & More Accountable

**CivicSphere** is a web-based civic grievance management platform designed to transform traditional complaint portals into an intelligent, location-aware and accountability-driven system.

[🚀 Features](#-key-features) •
[🧠 AI Engine](#-ai-powered-intelligence) •
[🏗️ Architecture](#️-system-architecture) •
[⚡ Installation](#-quick-start) •
[📡 API](#-api-endpoints) •
[🗂️ Structure](#️-project-structure)

</div>

---

## 📌 Table of Contents

<details>
<summary><b>Click to expand</b></summary>

* [About CivicSphere](#-about-civicsphere)
* [Problem Statement](#-problem-statement)
* [Solution](#-solution)
* [Key Features](#-key-features)
* [AI-Powered Intelligence](#-ai-powered-intelligence)
* [Image Severity Analysis](#-image-severity-analysis)
* [Geo-Fencing & Location Mapping](#-geo-fencing--location-mapping)
* [Complaint Lifecycle](#-complaint-lifecycle)
* [Role-Based System](#-role-based-system)
* [PMC Administration Dashboard](#-pmc-administration-dashboard)
* [Citizen Experience](#-citizen-experience)
* [SLA & Escalation](#-sla--escalation)
* [Transparency](#-public-transparency)
* [Technology Stack](#️-technology-stack)
* [System Architecture](#️-system-architecture)
* [Data Flow](#-data-flow)
* [Database Design](#-database-design)
* [Project Structure](#️-project-structure)
* [Quick Start](#-quick-start)
* [Environment Variables](#-environment-variables)
* [API Endpoints](#-api-endpoints)
* [Testing](#-testing)
* [Troubleshooting](#-troubleshooting)
* [Security & Privacy](#-security--privacy)
* [Why CivicSphere?](#-why-civicsphere)
* [Future Scope](#-future-scope)
* [Contributing](#-contributing)
* [Author](#-author)

</details>

---

# 🌆 About CivicSphere

Urban areas regularly face civic infrastructure problems such as:

* 🕳️ Potholes
* 🗑️ Garbage accumulation
* 🚰 Drainage and sewer issues
* 💡 Street-light failures
* ⚠️ Open manholes
* 🛣️ Road and infrastructure damage

Traditional complaint portals generally focus on **submitting complaints**, but do not always provide intelligent classification, location-aware routing, severity prioritization, transparent monitoring or automated escalation.

CivicSphere addresses this gap by connecting:

> **Citizen Reporting + Location Intelligence + AI Classification + Severity Analysis + Administrative Workflows + SLA Monitoring**

The project documentation defines the platform around geo-fenced reporting, area-level assignment, escalation and public monitoring while keeping citizen identity protected.

---

# ❗ Problem Statement

Existing civic grievance systems can suffer from:

| Challenge              | Traditional Approach     | CivicSphere Approach      |
| ---------------------- | ------------------------ | ------------------------- |
| Complaint verification | Manual / semi-manual     | AI-assisted analysis      |
| Prioritization         | Basic or manual          | AI-based priority         |
| Location handling      | User-entered             | GPS + reverse geocoding   |
| Routing                | Manual assignment        | Area-based assignment     |
| Resolution deadlines   | Limited tracking         | SLA monitoring            |
| Delayed complaints     | Manual follow-up         | Automatic escalation      |
| Public visibility      | Limited                  | Transparency feed         |
| Citizen identity       | Often exposed internally | Anonymous public identity |

The original project specification identifies manual verification, lack of severity prioritization, missing time limits, weak escalation and limited transparency as core problems.

---

# 💡 Solution

CivicSphere provides a unified civic issue workflow:

```text
Citizen
   ↓
Report Civic Issue
   ↓
Capture Image + GPS
   ↓
Pune Geo-Fence Validation
   ↓
AI Complaint Classification
   ↓
AI Image Severity Analysis
   ↓
Area / Constituency Detection
   ↓
Ward Administrator Assignment
   ↓
SLA Monitoring
   ↓
Resolved ───────────────┐
                        │
                        ↓
                 PMC HQ Escalation
```

This turns a simple complaint submission system into a **civic issue intelligence and management platform**.

---

# 🚀 Key Features

## 👤 Citizen Features

* 🔐 Secure citizen registration and login
* 📧 Email-based account registration
* 📝 Civic complaint submission
* 📸 Image-based complaint reporting
* 📍 GPS-based location capture
* 🗺️ Pune geo-fence validation
* 🏷️ Automatic complaint categorization
* 🧠 AI-based priority classification
* 📊 Complaint status tracking
* 💬 AI-powered citizen chatbot
* 📰 Public complaint feed
* 🕵️ Anonymous public identity

---

## 🤖 AI Features

CivicSphere uses AI to assist with complaint intelligence.

### Text-Based Complaint Classification

The AI classifies complaints into:

```text
Pothole
Garbage
Drainage
Street Light
Manhole
Other
```

It also determines:

```text
Priority
├── High
├── Medium
└── Low
```

and produces:

* Estimated resolution days
* Urgency reason
* Department to notify
* Confidence score

Example:

```json
{
  "category": "Pothole",
  "priority": "High",
  "estimated_days": 2,
  "urgency_reason": "Major pothole near a high-traffic school zone",
  "department_to_notify": "Road Department",
  "confidence_score": 0.92
}
```

The current classification service is implemented in `backend/ai_classifier.py` and is built around Google Gemini. The repository also contains a fallback classification flow for cases where AI is unavailable.

---

# 🧠 AI-Powered Intelligence

CivicSphere does not simply store complaints. It performs **automated triage**.

### AI Classification Pipeline

```text
Complaint Description
        │
        ▼
   Gemini AI Engine
        │
        ├── Category
        ├── Priority
        ├── Department
        ├── Resolution Estimate
        ├── Urgency Reason
        └── Confidence Score
```

### Priority Logic

| Priority  | Typical Interpretation                                        |
| --------- | ------------------------------------------------------------- |
| 🔴 High   | Safety risk, major infrastructure failure, high public impact |
| 🟠 Medium | Moderate issue affecting residents                            |
| 🟢 Low    | Minor or non-urgent maintenance issue                         |

The classification prompt in the current code explicitly evaluates safety hazards, traffic impact, critical infrastructure and issue urgency.

---

# 📸 Image Severity Analysis

CivicSphere also analyzes submitted complaint images using a Gemini vision workflow.

### Severity Score

```text
90–100  → Critical
70–89   → High
40–69   → Medium
0–39    → Low
```

### AI evaluates:

* Safety hazards
* Scale of the issue
* Public impact
* Traffic obstruction
* Waterlogging / flooding
* Open manholes
* Electrical hazards
* Structural damage

### Example Output

```json
{
  "severity_score": 92,
  "severity_level": "Critical",
  "safety_hazard": true,
  "urgency": "Immediate",
  "recommended_priority": "High",
  "issue_type": "Open Manhole",
  "estimated_resolution_days": 1
}
```

The repository includes `image_severity_analyzer.py` and dashboard functionality for severity scoring, filtering and prioritization.

---

# 📍 Geo-Fencing & Location Mapping

CivicSphere uses location intelligence to ensure that complaints are associated with the intended geographic area.

### Workflow

```text
Browser GPS
    ↓
Latitude / Longitude
    ↓
Pune Boundary Validation
    ↓
Reverse Geocoding
    ↓
Area / Constituency Detection
```

The original design specifies that citizens must be physically located inside Pune city to submit complaints and that location information is used for automatic area assignment.

### Technologies

* Google Maps JavaScript API
* Google Geocoding API
* GeoJSON boundary mapping
* Browser geolocation

---

# 🔄 Complaint Lifecycle

Every complaint moves through a structured lifecycle.

```text
📝 Submitted
      ↓
🤖 AI Classified
      ↓
📍 Area Assigned
      ↓
👮 Ward Admin Review
      ↓
🔧 In Progress
      ↓
✅ Resolved
```

When the SLA expires:

```text
🔧 In Progress
      ↓
⏰ SLA Exceeded
      ↓
🚨 Escalated
      ↓
🏢 PMC Headquarters
```

---

# 👥 Role-Based System

CivicSphere supports multiple roles.

## 👤 Citizen

Citizens can:

* Create accounts
* Submit complaints
* Upload images
* Track complaint status
* View public complaints
* Interact with the AI chatbot

---

## 👮 Ward Administrator

Ward admins can:

* View area complaints
* Review AI classifications
* Re-classify complaints
* View severity levels
* Update complaint status
* Manage SLA-related actions
* Upload resolution proof

---

## 🏛️ PMC Administrator

The PMC administrator receives a city-wide operational view.

### Dashboard includes:

* Total complaints
* Pending complaints
* In-progress complaints
* Resolved complaints
* Escalated complaints
* High-priority complaints
* Constituency filtering
* Priority filtering
* Department filtering
* Status filtering
* Analytics
* Heatmap visualization
* SLA monitoring

The current repository contains dedicated PMC dashboard routes and frontend implementation for these city-wide functions.

---

# 🏛️ PMC Administration Dashboard

The PMC dashboard is designed for centralized monitoring.

## 📊 Dashboard KPIs

```text
┌─────────────────┐
│ Total Complaints│
├─────────────────┤
│ Pending         │
├─────────────────┤
│ In Progress     │
├─────────────────┤
│ Resolved        │
├─────────────────┤
│ Escalated       │
├─────────────────┤
│ High Priority   │
└─────────────────┘
```

## 📈 Analytics

The dashboard can provide:

* Constituency-wise complaint counts
* Department workload
* Complaint status distribution
* Priority distribution
* Most common complaint category
* Average resolution time
* Escalation rate

## 🗺️ Heatmap

Complaint locations can be visualized using:

```text
Latitude
Longitude
Status
Priority
Category
```

This enables geographic analysis of civic problems.

---

# 💬 AI Citizen Chatbot

CivicSphere contains an AI chatbot for citizen assistance.

### The chatbot can help with:

* How to submit a complaint
* Complaint categories
* Complaint status
* SLA information
* AI classification explanations
* General platform questions

### Context Awareness

The chatbot implementation retrieves the citizen's recent complaint information from MongoDB and uses session-based conversation context.

### Example

```text
Citizen:
"What is the status of my complaint?"

        ↓

Chatbot
        ↓
MongoDB Complaint History
        ↓
Context-Aware Response
```

---

# ⏱️ SLA & Escalation

A major CivicSphere concept is **time-bound complaint resolution**.

The project documentation describes an SLA-driven workflow in which unresolved complaints are escalated to PMC Headquarters.

### Typical Lifecycle

```text
Complaint Assigned
      ↓
SLA Timer Starts
      ↓
      ├── Resolved → ✅ Close
      │
      └── Deadline Exceeded
                ↓
          🚨 Escalation
                ↓
             PMC HQ
```

The current implementation includes automatic SLA checking and escalation handling.

---

# 📰 Public Transparency

CivicSphere includes a public-facing complaint feed.

Citizens can see:

* Complaint category
* Area
* Status
* Resolution information
* Public activity

while the platform is designed not to expose the citizen's private identity publicly.

The original specification explicitly calls for public visibility with anonymous user identifiers.

---

# 🏅 Trust & Citizen Recognition

The original CivicSphere specification also includes a citizen engagement layer:

```text
Verified Contributions
        ↓
Trust Score
        ↓
Badge
├── Bronze
├── Silver
└── Gold
```

It further proposes certificate generation after verified contributions and a future policy-based points system.

These elements are part of the broader CivicSphere design and can be extended as the platform evolves.

---

# 🛡️ Security & Privacy

CivicSphere uses multiple protection mechanisms.

### 🔐 Authentication

* Password hashing with Werkzeug
* Session-based authentication
* Role-based authorization
* Citizen / Ward Admin / PMC Admin separation

### 🔒 Privacy

* Public-facing anonymity
* Internal identity storage
* Controlled admin access

### 🌍 Geo Security

* Pune boundary validation
* GPS verification
* Location-aware complaint processing

### 🧱 Database Security

MongoDB indexes are created for:

* User email
* Role + constituency
* Complaint constituency
* Complaint reporter
* Complaint status
* SLA deadline
* Assigned administrator

---

# 🗄️ Database Design

CivicSphere currently uses **MongoDB** as its application database.

## `users`

Stores:

```text
_id
name
email
password
role
constituency
status
created_at
```

Supported roles include:

```text
citizen
ward_admin
pmc_admin
```

---

## `complaints`

Stores complaint information such as:

```text
_id
description
category
priority
status
reported_by
constituency
assigned_admin
latitude
longitude
sla_deadline
department_to_notify
estimated_days
confidence_score
image_severity_score
severity_level
safety_hazard
urgency
severity_analysis
```

---

## `constituencies`

Stores area/constituency information used for routing and administration.

The repository includes seed data for Pune constituencies and ward administrators.

---

# 🏗️ System Architecture

```text
                   ┌─────────────────────────┐
                   │        CITIZEN          │
                   │   Web Application       │
                   └────────────┬────────────┘
                                │
                                ▼
                   ┌─────────────────────────┐
                   │     LOCATION LAYER      │
                   │ GPS + Google Maps API   │
                   │ + GeoJSON Geo-Fencing   │
                   └────────────┬────────────┘
                                │
                                ▼
                   ┌─────────────────────────┐
                   │      FLASK BACKEND      │
                   │ REST APIs + Sessions    │
                   └────────────┬────────────┘
                                │
                  ┌─────────────┴─────────────┐
                  ▼                           ▼
       ┌────────────────────┐       ┌────────────────────┐
       │    GEMINI AI       │       │     MONGODB         │
       │ Complaint Analysis │       │ Users + Complaints  │
       │ Image Severity     │       │ + Constituencies    │
       └──────────┬─────────┘       └──────────┬─────────┘
                  │                            │
                  └────────────┬───────────────┘
                               ▼
                 ┌─────────────────────────┐
                 │   WARD ADMIN DASHBOARD  │
                 └────────────┬────────────┘
                              │
                     SLA / Escalation
                              │
                              ▼
                 ┌─────────────────────────┐
                 │    PMC HQ DASHBOARD     │
                 └─────────────────────────┘
```

The original project architecture similarly defines citizen, location, backend, AI, area administration and PMC escalation layers.

---

# 🔁 Data Flow

```text
1. Citizen logs in
        ↓
2. Selects civic issue
        ↓
3. Captures image
        ↓
4. Captures GPS coordinates
        ↓
5. Pune geo-fence validation
        ↓
6. Reverse geocoding
        ↓
7. AI complaint classification
        ↓
8. Image severity analysis
        ↓
9. Constituency detection
        ↓
10. Complaint stored in MongoDB
        ↓
11. Assigned to Ward Admin
        ↓
12. Appears in citizen/public feed
        ↓
13. Admin updates status
        ↓
14. Resolution proof uploaded
        ↓
15. Complaint resolved
        ↓
16. If SLA exceeded → PMC HQ escalation
```

---

# 🛠️ Technology Stack

## Frontend

* HTML
* CSS
* JavaScript
* Responsive dashboard UI

> The original architecture documentation proposes React.js with Tailwind CSS / Bootstrap and Axios; the current repository implementation contains server-rendered Flask templates and JavaScript-based UI components.

## Backend

* Python
* Flask
* Flask-CORS
* REST APIs
* Session-based access control
* Werkzeug password hashing

## AI

* Google Gemini API
* Gemini text classification
* Gemini vision-based severity analysis

## Database

* MongoDB
* PyMongo
* MongoDB indexes
* Aggregation pipelines for analytics

## Location Services

* Google Maps JavaScript API
* Google Geocoding API
* Browser Geolocation
* GeoJSON boundaries

## Communication

* SMTP email notifications

## Visualization

* Matplotlib
* Dashboard analytics
* Geographic heatmap data

---

# 📁 Project Structure

```text
CivicSphere/
│
├── README.md
│
└── backend/
    │
    ├── app.py
    ├── mongo_config.py
    ├── firebase_config.py
    ├── ai_classifier.py
    ├── image_severity_analyzer.py
    ├── email_service.py
    ├── requirements.txt
    ├── .env.example
    │
    ├── seed_constituencies.py
    ├── seed_ward_admins.py
    ├── seed_pmc_admin.py
    │
    ├── templates/
    │   ├── home.html
    │   ├── login.html
    │   ├── signup.html
    │   ├── report.html
    │   ├── citizen_dashboard.html
    │   ├── ward_dashboard.html
    │   ├── pmc_dashboard.html
    │   └── test_camera_location.html
    │
    ├── static/
    │   └── images/
    │
    ├── test_login_api.py
    ├── test_pmc_login.py
    ├── test_pmc_dashboard.py
    ├── test_report_page.py
    └── ...
```

---

# ⚡ Quick Start

## 1️⃣ Clone the Repository

```bash
git clone https://github.com/avaleajay170/CivicSphere.git
cd CivicSphere
```

---

## 2️⃣ Navigate to Backend

```bash
cd backend
```

---

## 3️⃣ Create Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 4️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🗄️ MongoDB Setup

Make sure MongoDB is installed and running locally.

Default connection:

```text
mongodb://127.0.0.1:27017
```

Database name:

```text
civicsphere
```

Verify MongoDB:

```bash
mongosh
```

---

# 🔑 Environment Variables

Create a `.env` file inside `backend/`.

Example:

```env
MONGO_URI=mongodb://127.0.0.1:27017

GEMINI_API_KEY=your_gemini_api_key

GOOGLE_MAPS_API_KEY=your_google_maps_api_key

SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@example.com
SENDER_PASSWORD=your_app_password
SENDER_NAME=CivicSphere
```

### ⚠️ Important

Never commit your real:

* API keys
* Email passwords
* Service credentials
* Database credentials

to GitHub.

---

# 🌱 Seed the Database

Run:

```bash
python seed_constituencies.py
python seed_ward_admins.py
```

These scripts populate the constituency and ward-admin data required for the application.

---

# ▶️ Run the Application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

---

# 🧪 Testing the Application

## Citizen Flow

```text
/signup
   ↓
Create Citizen Account
   ↓
/login
   ↓
/report
   ↓
Submit Complaint
   ↓
Citizen Dashboard
```

---

## Ward Admin Flow

```text
/login
   ↓
Ward Admin Authentication
   ↓
/ward-dashboard
   ↓
Review AI Classification
   ↓
Review Severity
   ↓
Update Complaint
```

---

## PMC Admin Flow

```text
/login
   ↓
PMC Admin Authentication
   ↓
/pmc-dashboard
   ↓
View City-Wide Complaints
   ↓
Analytics
   ↓
Heatmap
   ↓
Escalated Complaints
```

---

# 📡 API Endpoints

## Authentication

```http
POST /api/signup
POST /login
```

---

## Complaint APIs

```http
POST /submit-complaint
POST /api/complaint/update
GET  /api/citizen/complaints/<user_id>
GET  /api/ward/complaints/<admin_id>
```

---

## AI APIs

```http
POST /api/classify-complaint
```

Used to classify or re-classify complaints.

---

## Location APIs

```http
POST /verify-location
POST /reverse-geocode
GET  /api/constituencies
```

---

## PMC APIs

```http
GET /api/pmc/complaints
GET /api/pmc/analytics
GET /api/pmc/heatmap
```

---

## Chatbot

```http
POST /api/chatbot
```

Citizen-only AI assistance endpoint.

---

# 🧪 Basic API Testing

### Constituencies

```bash
curl http://localhost:5000/api/constituencies
```

### MongoDB

```bash
mongosh
```

Then:

```javascript
use civicsphere
show collections
```

---

# 🔧 Troubleshooting

<details>
<summary>❌ MongoDB connection error</summary>

Check whether MongoDB is running:

```bash
mongosh
```

Verify:

```text
mongodb://127.0.0.1:27017
```

</details>

<details>
<summary>❌ ModuleNotFoundError</summary>

Run:

```bash
pip install -r requirements.txt
```

</details>

<details>
<summary>❌ AI classification unavailable</summary>

Verify your Gemini API configuration in `.env`.

The classifier includes fallback handling when the AI service is unavailable.

</details>

<details>
<summary>❌ Camera or location not working</summary>

Check that the browser has permission to access:

* Camera
* Location

The repository also contains:

```text
/test-camera-location
```

for diagnostics.

</details>

<details>
<summary>❌ No complaints showing in dashboard</summary>

Run the seed scripts:

```bash
python seed_constituencies.py
python seed_ward_admins.py
```

Then restart Flask.

</details>

---

# 🔐 Security & Privacy

CivicSphere incorporates:

```text
Password Hashing
      +
Session Authentication
      +
Role-Based Access Control
      +
Location Validation
      +
Input Validation
      +
Anonymous Public Identity
      +
MongoDB Access Control
```

The architecture specification emphasizes public anonymity, role-based administrative access and database security rules.

---

# 🌟 Why CivicSphere?

CivicSphere combines multiple layers that are usually handled independently:

```text
              ┌────────────────────┐
              │  Citizen Reporting │
              └─────────┬──────────┘
                        │
               ┌────────▼────────┐
               │ Location Intel. │
               └────────┬────────┘
                        │
                ┌───────▼───────┐
                │   AI Triage   │
                └───────┬───────┘
                        │
              ┌─────────▼─────────┐
              │ Severity Analysis │
              └─────────┬─────────┘
                        │
                 ┌──────▼──────┐
                 │ Ward Admin  │
                 └──────┬──────┘
                        │
                 ┌──────▼──────┐
                 │ SLA Engine  │
                 └──────┬──────┘
                        │
                 ┌──────▼──────┐
                 │   PMC HQ    │
                 └─────────────┘
```

The project's original design identifies AI validation, Pune-only geo-fencing, area-level administration, escalation, transparency and citizen trust mechanisms as its distinguishing concepts.

---

# 📈 Future Scope

Potential extensions described in the project documentation include:

* 🌐 Integration with existing PMC applications
* 🔮 Predictive infrastructure failure analysis
* 🏙️ Expansion to additional cities and states
* 🎁 Policy-based citizen service incentives
* 📊 Advanced smart-city analytics
* 🌍 Multi-language citizen support

---

# 🤝 Contributing

Contributions are welcome.

```bash
# Fork the repository

# Create a feature branch
git checkout -b feature/your-feature

# Make your changes

# Commit
git add .
git commit -m "Add your feature"

# Push
git push origin feature/your-feature

# Open a Pull Request
```

---

# 📄 Documentation

The repository contains additional technical documentation covering:

* AI classification
* Image severity analysis
* Deployment
* Email notifications
* MongoDB migration
* PMC dashboard
* Authentication troubleshooting
* Report-page debugging
* Testing

Start with:

```text
backend/SETUP_GUIDE.md
backend/AI_CLASSIFICATION_GUIDE.md
backend/IMAGE_SEVERITY_ANALYSIS_SETUP.md
backend/PMC_DASHBOARD_IMPLEMENTATION.md
backend/CHATBOT_FEATURE_IMPLEMENTATION.md
```

---

# 🧑‍💻 Author

### **Ajay Avale**

GitHub:
👉 https://github.com/avaleajay170

Project:
👉 https://github.com/avaleajay170/CivicSphere

---

# 📜 Project Vision

> **CivicSphere aims to move civic grievance handling from simple complaint submission toward intelligent, transparent and accountable civic issue management.**

The project documentation describes the larger objective as improving civic response time, accountability, transparency, public trust and citizen participation.

---

<div align="center">

### 🏙️ CivicSphere

**Report smarter. Resolve faster. Build better cities.**

⭐ Star the repository if you find the project useful.

</div>
