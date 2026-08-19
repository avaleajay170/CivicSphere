from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_cors import CORS
from mongo_config import db, users_collection, complaints_collection, constituencies_collection
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from bson import ObjectId
from ai_classifier import classify_complaint
from image_severity_analyzer import analyze_complaint_image, get_fallback_analysis
from email_service import send_complaint_resolved_email
import secrets
import io
import base64
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend
import matplotlib.pyplot as plt
from collections import Counter

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
print("✅ Environment variables loaded from .env file")

GOOGLE_MAPS_API_KEY = "AIzaSyDVf0YBEZ-lPQR2ft2p9yb35JV9Np5IQb4"

app = Flask(__name__)
CORS(app, supports_credentials=True)

# Session configuration
app.secret_key = secrets.token_hex(32)
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# --------------------------------------------------
# HOME & STATIC PAGES
# --------------------------------------------------

@app.route("/")
def home_page():
    return render_template("home.html")

@app.route("/login")
def login_page():
    return render_template("login.html")

@app.route("/signup")
def signup_page():
    return render_template("signup.html")

@app.route("/test-camera-location")
def test_camera_location():
    """Diagnostic page to test camera and location permissions"""
    return render_template("test_camera_location.html")

@app.route("/citizen-dashboard")
def citizen_dashboard():
    if 'user_id' not in session or session.get('role') != 'citizen':
        return redirect(url_for('login_page'))

    try:
        user = users_collection.find_one({"_id": ObjectId(session['user_id'])})
        if not user:
            session.clear()
            return redirect(url_for('login_page'))
    except Exception as e:
        session.clear()
        return redirect(url_for('login_page'))

    return render_template("citizen_dashboard.html")

@app.route("/ward-dashboard")
def ward_dashboard():
    if 'user_id' not in session or session.get('role') != 'ward_admin':
        return redirect(url_for('login_page'))
    return render_template("ward_dashboard.html")

@app.route("/pmc-dashboard")
def pmc_dashboard():
    if 'user_id' not in session or session.get('role') != 'pmc_admin':
        return redirect(url_for('login_page'))
    return render_template("pmc_dashboard.html")

@app.route("/report")
def report_page():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    return render_template("report.html")


# --------------------------------------------------
# AUTH APIs
# --------------------------------------------------

@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.json

    required = ["name", "email", "password", "role"]
    for f in required:
        if f not in data or not data[f]:
            return jsonify({"error": f"{f} is required"}), 400

    if data["role"] != "citizen":
        return jsonify({"error": "Only citizens can self-register"}), 403

    existing = users_collection.find_one({"email": data["email"]})
    if existing:
        return jsonify({"error": "User already exists"}), 400

    users_collection.insert_one({
        "name": data["name"],
        "email": data["email"],
        "password": generate_password_hash(data["password"]),
        "role": "citizen",
        "status": "active",
        "created_at": datetime.utcnow()
    })

    return jsonify({"message": "Citizen registered successfully"}), 201


@app.route("/login", methods=["POST"])
def login():
    data = request.json

    if "email" not in data or "password" not in data:
        return jsonify({"error": "Email and password required"}), 400

    user = users_collection.find_one({"email": data["email"]})
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    if not check_password_hash(user["password"], data["password"]):
        return jsonify({"error": "Invalid credentials"}), 401

    # Set session data
    session.clear()
    session['user_id'] = str(user["_id"])
    session['name'] = user["name"]
    session['email'] = user["email"]
    session['role'] = user["role"]
    session['constituency'] = user.get("constituency")
    session.permanent = True

    return jsonify({
        "message": "Login successful",
        "user": {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "role": user["role"],
            "constituency": user.get("constituency")
        }
    })

@app.route("/logout", methods=["POST", "GET"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully"}), 200

@app.route("/api/current-user", methods=["GET"])
def get_current_user():
    if 'user_id' not in session:
        return jsonify({"error": "Not authenticated"}), 401

    try:
        user = users_collection.find_one({"_id": ObjectId(session['user_id'])})
        if not user:
            session.clear()
            return jsonify({"error": "User not found"}), 404

        return jsonify({
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "role": user["role"],
            "constituency": user.get("constituency"),
            "status": user.get("status", "active")
        }), 200
    except Exception as e:
        print(f"⚠️ Error fetching user: {e}")
        return jsonify({"error": "Failed to fetch user data"}), 500

# --------------------------------------------------
# GEO-FENCING (PUNE ONLY)
# --------------------------------------------------

PUNE_BOUNDARY = {
    "min_lat": 18.40,
    "max_lat": 18.75,
    "min_lng": 73.70,
    "max_lng": 74.05
}

def is_inside_pune(lat, lng):
    return (
        PUNE_BOUNDARY["min_lat"] <= lat <= PUNE_BOUNDARY["max_lat"] and
        PUNE_BOUNDARY["min_lng"] <= lng <= PUNE_BOUNDARY["max_lng"]
    )

@app.route("/verify-location", methods=["POST"])
def verify_location():
    data = request.json
    lat = data.get("latitude")
    lng = data.get("longitude")

    if lat is None or lng is None:
        return jsonify({"error": "Latitude & longitude required"}), 400

    return jsonify({
        "inside_pune": is_inside_pune(lat, lng)
    })

# --------------------------------------------------
# CONSTITUENCIES API
# --------------------------------------------------

@app.route("/api/constituencies")
def get_constituencies():
    docs = constituencies_collection.find({"active": True})
    return jsonify([
        {
            "id": d.get("constituency_id"),  # Use constituency_id (slug) for matching
            "name": d["name"],
            "_id": str(d["_id"])  # Keep ObjectId for reference
        }
        for d in docs
    ])

# --------------------------------------------------
# SUBMIT COMPLAINT (FINAL – ONLY ONE)
# --------------------------------------------------

@app.route("/submit-complaint", methods=["POST"])
def submit_complaint():
    # Check if user is logged in
    if 'user_id' not in session:
        return jsonify({"error": "Authentication required"}), 401

    data = request.json

    required = ["category", "description", "latitude", "longitude", "constituency", "image"]
    for f in required:
        if f not in data or not data[f]:
            return jsonify({"error": f"{f} missing"}), 400

    if not is_inside_pune(data["latitude"], data["longitude"]):
        return jsonify({"error": "Outside Pune city"}), 403

    # Find ward admin for this constituency
    admin = users_collection.find_one({
        "role": "ward_admin",
        "constituency": data["constituency"]
    })

    assigned_admin = str(admin["_id"]) if admin else None

    # Get address from coordinates
    address = data.get("address") or get_address_from_latlng(
        data["latitude"], data["longitude"]
    )

    # 🔥 AI CLASSIFICATION - Automatically classify the complaint
    try:
        ai_classification = classify_complaint(
            description=data["description"],
            location_type=None,  # Could be extracted from address if needed
            landmark=data.get("landmark") or address  # Use address as landmark if available
        )
        print(f"✅ [Submit Complaint] AI Classification completed:")
        print(f"   - Category: {ai_classification['category']}")
        print(f"   - Priority: {ai_classification['priority']}")
    except Exception as e:
        print(f"⚠️ AI classification error: {e}")
        import traceback
        traceback.print_exc()
        # Use default values if AI fails
        ai_classification = {
            "category": data["category"],
            "priority": "Medium",
            "estimated_days": 7,
            "urgency_reason": "Pending classification",
            "department_to_notify": "General Administration",
            "confidence_score": 0.0
        }

    # 🔥 IMAGE SEVERITY ANALYSIS - Analyze complaint image for severity
    severity_data = {}
    if data.get("image"):
        try:
            print("🔍 Analyzing complaint image for severity...")
            severity_result = analyze_complaint_image(data["image"], data["description"])
            severity_data = {
                "image_severity_score": severity_result["severity_score"],
                "severity_level": severity_result["severity_level"],
                "safety_hazard": severity_result["safety_hazard"],
                "urgency": severity_result["urgency"],
                "severity_analysis": severity_result["analysis"],
                "issue_type": severity_result["issue_type"]
            }
            print(f"✅ Severity analysis: {severity_result['severity_level']} (Score: {severity_result['severity_score']})")
        except Exception as e:
            print(f"⚠️ Image severity analysis failed: {e}")
            # Use fallback analysis
            fallback = get_fallback_analysis()
            severity_data = {
                "image_severity_score": fallback["severity_score"],
                "severity_level": fallback["severity_level"],
                "safety_hazard": fallback["safety_hazard"],
                "urgency": fallback["urgency"],
                "severity_analysis": fallback["analysis"],
                "issue_type": fallback["issue_type"]
            }
    else:
        # No image provided - use fallback
        fallback = get_fallback_analysis()
        severity_data = {
            "image_severity_score": fallback["severity_score"],
            "severity_level": fallback["severity_level"],
            "safety_hazard": fallback["safety_hazard"],
            "urgency": fallback["urgency"],
            "severity_analysis": fallback["analysis"],
            "issue_type": fallback["issue_type"]
        }

    # Insert complaint with AI classification and severity analysis
    complaint_doc = {
        "category": ai_classification["category"],  # Use AI-classified category
        "user_selected_category": data["category"],  # Keep original user selection
        "description": data["description"],
        "latitude": data["latitude"],
        "longitude": data["longitude"],
        "address": address,
        "constituency": data["constituency"],
        "reported_by": session['user_id'],  # Use session user_id
        "assigned_admin": assigned_admin,
        "image": data["image"],
        "status": "pending",
        "created_at": datetime.utcnow(),
        "sla_deadline": datetime.utcnow() + timedelta(days=7),
        "escalated": False,
        # AI Classification fields
        "priority": ai_classification["priority"],
        "estimated_days": ai_classification["estimated_days"],
        "urgency_reason": ai_classification["urgency_reason"],
        "department_to_notify": ai_classification["department_to_notify"],
        "confidence_score": ai_classification["confidence_score"],
        # Image Severity Analysis fields
        **severity_data
    }

    try:
        result = complaints_collection.insert_one(complaint_doc)
        return jsonify({
            "message": "Complaint submitted successfully",
            "complaint_id": str(result.inserted_id),
            "ai_classification": ai_classification
        }), 201
    except Exception as e:
        print(f"⚠️ Database error: {e}")
        return jsonify({"error": "Failed to submit complaint"}), 500

# --------------------------------------------------
# WARD ADMIN – FETCH COMPLAINTS
# --------------------------------------------------
@app.route("/api/ward/complaints/<admin_id>")
def ward_complaints(admin_id):
    # Verify authentication
    if 'user_id' not in session:
        return jsonify({"error": "Authentication required"}), 401

    # Verify user is accessing their own data
    if session['user_id'] != admin_id or session.get('role') != 'ward_admin':
        return jsonify({"error": "Unauthorized access"}), 403

    try:
        # Convert admin_id to ObjectId
        try:
            admin_obj_id = ObjectId(admin_id)
        except:
            return jsonify({"error": "Invalid admin ID"}), 400

        admin = users_collection.find_one({"_id": admin_obj_id})
        if not admin:
            return jsonify({"error": "Admin not found"}), 404

        constituency = admin.get("constituency")

        # Query complaints for this ward
        docs = complaints_collection.find({"constituency": constituency})

        result = []
        now = datetime.utcnow()

        for c in docs:
            complaint_id = str(c["_id"])

            # 🔥 SLA & ESCALATION LOGIC
            # If the current time is past the deadline and it's not resolved, escalate it
            sla_deadline = c.get("sla_deadline")
            if c.get("status") != "resolved" and sla_deadline and now > sla_deadline:
                complaints_collection.update_one(
                    {"_id": c["_id"]},
                    {"$set": {
                        "status": "escalated",
                        "escalated": True
                    }}
                )
                c["status"] = "escalated"

            result.append({
                "id": complaint_id,
                "category": c.get("category"),
                "description": c.get("description"),
                "status": c.get("status"),
                "officer": c.get("assigned_officer", "Not Assigned"),
                "created_at": c.get("created_at").strftime("%d %b %Y") if c.get("created_at") else "N/A",
                "sla_deadline": sla_deadline.strftime("%d %b %Y") if sla_deadline else "N/A",
                # AI Classification fields
                "priority": c.get("priority", "Medium"),
                "department_to_notify": c.get("department_to_notify", "General Administration"),
                "urgency_reason": c.get("urgency_reason", ""),
                "confidence_score": c.get("confidence_score", 0.0),
                # Image Severity Analysis fields
                "image_severity_score": c.get("image_severity_score", 50),
                "severity_level": c.get("severity_level", "Medium"),
                "safety_hazard": c.get("safety_hazard", False),
                "urgency": c.get("urgency", "Normal"),
                "severity_analysis": c.get("severity_analysis", ""),
                "issue_type": c.get("issue_type", ""),
                # Image field
                "image": c.get("image")
            })

        # Sort by severity score (highest first), then by created_at
        result.sort(key=lambda x: (x.get('image_severity_score', 50), x.get('created_at', '')), reverse=True)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --------------------------------------------------
# WARD ADMIN – ANALYTICS WITH VISUALIZATIONS
# --------------------------------------------------
@app.route("/api/ward/analytics/<admin_id>")
def ward_analytics(admin_id):
    """Generate analytics visualizations for ward admin"""
    # Verify authentication
    if 'user_id' not in session:
        return jsonify({"error": "Authentication required"}), 401

    # Verify user is accessing their own data
    if session['user_id'] != admin_id or session.get('role') != 'ward_admin':
        return jsonify({"error": "Unauthorized access"}), 403

    try:
        # Get admin info
        admin = users_collection.find_one({"_id": ObjectId(admin_id)})
        if not admin:
            return jsonify({"error": "Admin not found"}), 404

        constituency = admin.get("constituency")

        # Query complaints for this ward
        complaints = list(complaints_collection.find({"constituency": constituency}))

        if not complaints:
            return jsonify({"error": "No complaints data available"}), 404

        # Set PMC color scheme
        pmc_maroon = '#8e2157'
        pmc_gold = '#f3af3d'
        colors = [pmc_maroon, pmc_gold, '#3498db', '#2ecc71', '#e74c3c', '#95a5a6']

        # 1. Category Distribution Chart
        categories = [c.get('category', 'Unknown') for c in complaints]
        category_counts = Counter(categories)

        fig1, ax1 = plt.subplots(figsize=(8, 6))
        ax1.bar(category_counts.keys(), category_counts.values(), color=colors[:len(category_counts)])
        ax1.set_title('Complaints by Category', fontsize=14, fontweight='bold', color=pmc_maroon)
        ax1.set_xlabel('Category', fontsize=11)
        ax1.set_ylabel('Number of Complaints', fontsize=11)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        buf1 = io.BytesIO()
        plt.savefig(buf1, format='png', dpi=100, bbox_inches='tight')
        buf1.seek(0)
        category_chart = f"data:image/png;base64,{base64.b64encode(buf1.read()).decode('utf-8')}"
        plt.close(fig1)

        # 2. Status Distribution Chart
        statuses = [c.get('status', 'pending') for c in complaints]
        status_counts = Counter(statuses)

        fig2, ax2 = plt.subplots(figsize=(8, 6))
        wedges, texts, autotexts = ax2.pie(
            status_counts.values(),
            labels=status_counts.keys(),
            autopct='%1.1f%%',
            colors=colors[:len(status_counts)],
            startangle=90
        )
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        ax2.set_title('Status Distribution', fontsize=14, fontweight='bold', color=pmc_maroon)
        plt.tight_layout()

        buf2 = io.BytesIO()
        plt.savefig(buf2, format='png', dpi=100, bbox_inches='tight')
        buf2.seek(0)
        status_chart = f"data:image/png;base64,{base64.b64encode(buf2.read()).decode('utf-8')}"
        plt.close(fig2)

        # 3. Trend Over Time Chart
        dates = [c.get('created_at') for c in complaints if c.get('created_at')]
        if dates:
            date_counts = Counter([d.strftime('%Y-%m-%d') for d in dates])
            sorted_dates = sorted(date_counts.items())

            fig3, ax3 = plt.subplots(figsize=(10, 6))
            ax3.plot([d[0] for d in sorted_dates], [d[1] for d in sorted_dates],
                    marker='o', linewidth=2, markersize=6, color=pmc_maroon)
            ax3.set_title('Complaint Trend Over Time', fontsize=14, fontweight='bold', color=pmc_maroon)
            ax3.set_xlabel('Date', fontsize=11)
            ax3.set_ylabel('Number of Complaints', fontsize=11)
            ax3.grid(True, alpha=0.3)
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()

            buf3 = io.BytesIO()
            plt.savefig(buf3, format='png', dpi=100, bbox_inches='tight')
            buf3.seek(0)
            trend_chart = f"data:image/png;base64,{base64.b64encode(buf3.read()).decode('utf-8')}"
            plt.close(fig3)
        else:
            trend_chart = ""

        # 4. Priority Breakdown Chart
        priorities = [c.get('priority', 'Medium') for c in complaints]
        priority_counts = Counter(priorities)

        fig4, ax4 = plt.subplots(figsize=(8, 6))
        priority_colors = {'High': '#e74c3c', 'Medium': '#f39c12', 'Low': '#95a5a6'}
        bar_colors = [priority_colors.get(p, '#95a5a6') for p in priority_counts.keys()]
        ax4.bar(priority_counts.keys(), priority_counts.values(), color=bar_colors)
        ax4.set_title('Priority Breakdown', fontsize=14, fontweight='bold', color=pmc_maroon)
        ax4.set_xlabel('Priority Level', fontsize=11)
        ax4.set_ylabel('Number of Complaints', fontsize=11)
        plt.tight_layout()

        buf4 = io.BytesIO()
        plt.savefig(buf4, format='png', dpi=100, bbox_inches='tight')
        buf4.seek(0)
        priority_chart = f"data:image/png;base64,{base64.b64encode(buf4.read()).decode('utf-8')}"
        plt.close(fig4)

        return jsonify({
            "category_chart": category_chart,
            "status_chart": status_chart,
            "trend_chart": trend_chart,
            "priority_chart": priority_chart,
            "total_complaints": len(complaints),
            "constituency": constituency
        })

    except Exception as e:
        print(f"⚠️ Error generating analytics: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/complaints/all")
def all_complaints():
    docs = complaints_collection.find().sort("created_at", -1)

    data = []
    for c in docs:
        # Get user info for display
        user = users_collection.find_one({"_id": ObjectId(c.get("reported_by"))}) if c.get("reported_by") else None
        user_name = user.get("name") if user else "Pune Citizen"

        data.append({
            "id": str(c["_id"]),
            "category": c.get("category"),
            "description": c.get("description"),
            "constituency": c.get("constituency"),
            "status": c.get("status"),
            "latitude": c.get("latitude"),
            "longitude": c.get("longitude"),
            "created_at": c.get("created_at").strftime("%d %b %Y") if c.get("created_at") else "N/A",
            "priority": c.get("priority", "Medium"),
            "department_to_notify": c.get("department_to_notify", "General Administration"),
            "image": c.get("image"),  # Include Base64 image
            "user_name": user_name
        })
    return jsonify(data)

# --------------------------------------------------
# PMC ADMIN – FETCH ALL COMPLAINTS (CITY-WIDE)
# --------------------------------------------------
@app.route("/api/pmc/complaints")
def pmc_complaints():
    # Verify authentication
    if 'user_id' not in session:
        return jsonify({"error": "Authentication required"}), 401

    # Verify PMC admin role
    if session.get('role') != 'pmc_admin':
        return jsonify({"error": "Unauthorized access - PMC admin only"}), 403

    try:
        # Query all complaints
        docs = complaints_collection.find().sort("created_at", -1)

        result = []
        now = datetime.utcnow()

        for c in docs:
            complaint_id = str(c["_id"])

            # SLA & ESCALATION LOGIC
            sla_deadline = c.get("sla_deadline")
            if c.get("status") != "resolved" and sla_deadline and now > sla_deadline:
                complaints_collection.update_one(
                    {"_id": c["_id"]},
                    {"$set": {
                        "status": "escalated",
                        "escalated": True
                    }}
                )
                c["status"] = "escalated"

            result.append({
                "id": complaint_id,
                "category": c.get("category"),
                "description": c.get("description"),
                "status": c.get("status"),
                "constituency": c.get("constituency"),
                "assigned_admin": c.get("assigned_admin", "Not Assigned"),
                "created_at": c.get("created_at").strftime("%d %b %Y") if c.get("created_at") else "N/A",
                "sla_deadline": sla_deadline.strftime("%d %b %Y") if sla_deadline else "N/A",
                "latitude": c.get("latitude"),
                "longitude": c.get("longitude"),
                # AI Classification fields
                "priority": c.get("priority", "Medium"),
                "department_to_notify": c.get("department_to_notify", "General Administration"),
                "urgency_reason": c.get("urgency_reason", ""),
                "confidence_score": c.get("confidence_score", 0.0),
                "estimated_days": c.get("estimated_days", 5),
                # Image field
                "image": c.get("image")
            })

        result.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --------------------------------------------------
# PMC ADMIN – ANALYTICS API
# --------------------------------------------------
@app.route("/api/pmc/analytics")
def pmc_analytics():
    # Verify authentication
    if 'user_id' not in session:
        return jsonify({"error": "Authentication required"}), 401

    # Verify PMC admin role
    if session.get('role') != 'pmc_admin':
        return jsonify({"error": "Unauthorized access - PMC admin only"}), 403

    try:
        # Total complaints by status
        status_pipeline = [
            {"$group": {"_id": "$status", "count": {"$sum": 1}}}
        ]
        status_counts = list(complaints_collection.aggregate(status_pipeline))
        status_map = {item["_id"]: item["count"] for item in status_counts}

        # Total complaints by priority
        priority_pipeline = [
            {"$group": {"_id": "$priority", "count": {"$sum": 1}}}
        ]
        priority_counts = list(complaints_collection.aggregate(priority_pipeline))

        # Total complaints by constituency (ward performance)
        constituency_pipeline = [
            {"$group": {"_id": "$constituency", "count": {"$sum": 1}}}
        ]
        constituency_counts = list(complaints_collection.aggregate(constituency_pipeline))

        # Department workload
        department_pipeline = [
            {"$group": {"_id": "$department_to_notify", "count": {"$sum": 1}}}
        ]
        department_counts = list(complaints_collection.aggregate(department_pipeline))

        # Most common category
        category_pipeline = [
            {"$group": {"_id": "$category", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": 1}
        ]
        top_category = list(complaints_collection.aggregate(category_pipeline))

        # Average resolution time (for resolved complaints)
        resolved_complaints = complaints_collection.find({"status": "resolved"})
        resolution_times = []
        for c in resolved_complaints:
            created = c.get("created_at")
            # Assuming resolved complaints have a resolved_at field (if not, we'll skip this)
            # For now, we'll calculate based on estimated_days
            if created:
                resolution_times.append(c.get("estimated_days", 5))

        avg_resolution_time = sum(resolution_times) / len(resolution_times) if resolution_times else 0

        # Escalation rate
        total_complaints = complaints_collection.count_documents({})
        escalated_complaints = complaints_collection.count_documents({"status": "escalated"})
        escalation_rate = (escalated_complaints / total_complaints * 100) if total_complaints > 0 else 0

        return jsonify({
            "total_complaints": total_complaints,
            "pending": status_map.get("pending", 0),
            "in_progress": status_map.get("in_progress", 0),
            "resolved": status_map.get("resolved", 0),
            "escalated": status_map.get("escalated", 0),
            "high_priority": next((item["count"] for item in priority_counts if item["_id"] == "High"), 0),
            "priority_breakdown": priority_counts,
            "ward_performance": constituency_counts,
            "department_workload": department_counts,
            "top_category": top_category[0]["_id"] if top_category else "N/A",
            "avg_resolution_time": round(avg_resolution_time, 1),
            "escalation_rate": round(escalation_rate, 1)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --------------------------------------------------
# PMC ADMIN – HEATMAP DATA API
# --------------------------------------------------
@app.route("/api/pmc/heatmap")
def pmc_heatmap():
    # Verify authentication
    if 'user_id' not in session:
        return jsonify({"error": "Authentication required"}), 401

    # Verify PMC admin role
    if session.get('role') != 'pmc_admin':
        return jsonify({"error": "Unauthorized access - PMC admin only"}), 403

    try:
        # Fetch all complaints with coordinates
        docs = complaints_collection.find(
            {"latitude": {"$exists": True}, "longitude": {"$exists": True}},
            {"latitude": 1, "longitude": 1, "status": 1, "priority": 1, "category": 1}
        )

        heatmap_data = []
        for c in docs:
            heatmap_data.append({
                "lat": c.get("latitude"),
                "lng": c.get("longitude"),
                "status": c.get("status"),
                "priority": c.get("priority", "Medium"),
                "category": c.get("category")
            })

        return jsonify(heatmap_data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --------------------------------------------------
# PMC ADMIN – UNRESOLVED COMPLAINTS API
# --------------------------------------------------
@app.route("/api/pmc/complaints/unresolved")
def pmc_unresolved_complaints():
    """Fetch only unresolved complaints (pending, in_progress, escalated)"""
    # Verify authentication
    if 'user_id' not in session:
        return jsonify({"error": "Authentication required"}), 401

    # Verify PMC admin role
    if session.get('role') != 'pmc_admin':
        return jsonify({"error": "Unauthorized access - PMC admin only"}), 403

    try:
        # Query unresolved complaints
        docs = complaints_collection.find({
            "status": {"$in": ["pending", "in_progress", "escalated"]}
        }).sort("created_at", -1)

        result = []
        now = datetime.utcnow()

        for c in docs:
            complaint_id = str(c["_id"])

            # Check if complaint should be escalated (older than 5 days and not resolved)
            created_at = c.get("created_at")
            if created_at and c.get("status") != "resolved":
                days_old = (now - created_at).days
                if days_old >= 5 and c.get("status") != "escalated":
                    # Auto-escalate
                    complaints_collection.update_one(
                        {"_id": c["_id"]},
                        {"$set": {
                            "status": "escalated",
                            "escalated": True,
                            "escalated_to": "pmc_admin",
                            "escalation_date": now,
                            "escalation_reason": f"SLA exceeded - {days_old} days without resolution"
                        }}
                    )
                    c["status"] = "escalated"

            sla_deadline = c.get("sla_deadline")
            result.append({
                "id": complaint_id,
                "category": c.get("category"),
                "description": c.get("description"),
                "status": c.get("status"),
                "constituency": c.get("constituency"),
                "assigned_admin": c.get("assigned_admin", "Not Assigned"),
                "created_at": c.get("created_at").strftime("%d %b %Y") if c.get("created_at") else "N/A",
                "sla_deadline": sla_deadline.strftime("%d %b %Y") if sla_deadline else "N/A",
                "latitude": c.get("latitude"),
                "longitude": c.get("longitude"),
                "priority": c.get("priority", "Medium"),
                "department_to_notify": c.get("department_to_notify", "General Administration"),
                "urgency_reason": c.get("urgency_reason", ""),
                "confidence_score": c.get("confidence_score", 0.0),
                "estimated_days": c.get("estimated_days", 5),
                "image": c.get("image"),
                "escalation_reason": c.get("escalation_reason", "")
            })

        return jsonify(result)
    except Exception as e:
        print(f"⚠️ Error fetching unresolved complaints: {e}")
        return jsonify({"error": str(e)}), 500

# --------------------------------------------------
# PMC ADMIN – CITY FEED API
# --------------------------------------------------
@app.route("/api/pmc/city-feed")
def pmc_city_feed():
    """Fetch all complaints for city-wide transparency feed"""
    # Verify authentication
    if 'user_id' not in session:
        return jsonify({"error": "Authentication required"}), 401

    # Verify PMC admin role
    if session.get('role') != 'pmc_admin':
        return jsonify({"error": "Unauthorized access - PMC admin only"}), 403

    try:
        # Query all complaints sorted by most recent
        docs = complaints_collection.find().sort("created_at", -1)

        result = []
        for c in docs:
            # Get reporter info (anonymized)
            reporter_id = c.get("reported_by")
            reporter_name = "Anonymous Citizen"
            if reporter_id:
                try:
                    user = users_collection.find_one({"_id": ObjectId(reporter_id)})
                    if user:
                        # Anonymize: Show first name + first letter of last name
                        full_name = user.get("name", "Anonymous")
                        name_parts = full_name.split()
                        if len(name_parts) > 1:
                            reporter_name = f"{name_parts[0]} {name_parts[1][0]}."
                        else:
                            reporter_name = name_parts[0]
                except:
                    reporter_name = "Anonymous Citizen"

            result.append({
                "id": str(c["_id"]),
                "category": c.get("category"),
                "description": c.get("description"),
                "status": c.get("status"),
                "constituency": c.get("constituency"),
                "address": c.get("address", ""),
                "created_at": c.get("created_at").strftime("%d %b %Y, %I:%M %p") if c.get("created_at") else "N/A",
                "priority": c.get("priority", "Medium"),
                "department_to_notify": c.get("department_to_notify", "General Administration"),
                "image": c.get("image"),
                "reporter_name": reporter_name
            })

        return jsonify(result)
    except Exception as e:
        print(f"⚠️ Error fetching city feed: {e}")
        return jsonify({"error": str(e)}), 500

# --------------------------------------------------
# PMC ADMIN – MANUAL ESCALATION TRIGGER
# --------------------------------------------------
@app.route("/api/pmc/escalate-overdue", methods=["POST"])
def escalate_overdue_complaints():
    """Manually trigger escalation check for testing/maintenance"""
    # Verify authentication
    if 'user_id' not in session:
        return jsonify({"error": "Authentication required"}), 401

    # Verify PMC admin role
    if session.get('role') != 'pmc_admin':
        return jsonify({"error": "Unauthorized access - PMC admin only"}), 403

    try:
        now = datetime.utcnow()
        five_days_ago = now - timedelta(days=5)

        # Find all unresolved complaints older than 5 days
        overdue_complaints = complaints_collection.find({
            "status": {"$in": ["pending", "in_progress"]},
            "created_at": {"$lt": five_days_ago}
        })

        escalated_count = 0
        for complaint in overdue_complaints:
            days_old = (now - complaint.get("created_at")).days

            complaints_collection.update_one(
                {"_id": complaint["_id"]},
                {"$set": {
                    "status": "escalated",
                    "escalated": True,
                    "escalated_to": "pmc_admin",
                    "escalation_date": now,
                    "escalation_reason": f"SLA exceeded - {days_old} days without resolution"
                }}
            )
            escalated_count += 1

        print(f"✅ Escalated {escalated_count} overdue complaints")
        return jsonify({
            "success": True,
            "message": f"Escalated {escalated_count} overdue complaints",
            "count": escalated_count
        })
    except Exception as e:
        print(f"⚠️ Error escalating complaints: {e}")
        return jsonify({"error": str(e)}), 500

# --------------------------------------------------
# PMC ADMIN – BULK UPDATE API
# --------------------------------------------------
@app.route("/api/pmc/bulk-update", methods=["POST"])
def bulk_update_complaints():
    """Update multiple complaints at once"""
    # Verify authentication
    if 'user_id' not in session:
        return jsonify({"error": "Authentication required"}), 401

    # Verify PMC admin role
    if session.get('role') != 'pmc_admin':
        return jsonify({"error": "Unauthorized access - PMC admin only"}), 403

    data = request.json
    if not data or "complaint_ids" not in data or "updates" not in data:
        return jsonify({"error": "Missing complaint_ids or updates"}), 400

    try:
        complaint_ids = [ObjectId(id) for id in data["complaint_ids"]]
        updates = data["updates"]
        new_status = updates.get("status")

        # Build update payload
        update_payload = {"updated_at": datetime.utcnow()}

        if "status" in updates:
            update_payload["status"] = new_status
            # Add resolution timestamp if status is resolved
            if new_status == "resolved":
                update_payload["resolved_at"] = datetime.utcnow()
        if "priority" in updates:
            update_payload["priority"] = updates["priority"]
        if "department_to_notify" in updates:
            update_payload["department_to_notify"] = updates["department_to_notify"]
        if "assigned_admin" in updates:
            update_payload["assigned_admin"] = updates["assigned_admin"]

        # 🔥 EMAIL NOTIFICATION - Send emails if status is changing to "resolved"
        emails_sent = 0
        emails_failed = 0

        if new_status == "resolved":
            print(f"📧 Bulk update to RESOLVED - Checking for email notifications")

            # Fetch all complaints that are being updated
            complaints_to_update = complaints_collection.find({"_id": {"$in": complaint_ids}})

            for complaint in complaints_to_update:
                # Only send email if previous status was NOT resolved
                if complaint.get("status") != "resolved":
                    try:
                        reported_by_user_id = complaint.get("reported_by")

                        if reported_by_user_id:
                            citizen = users_collection.find_one({"_id": ObjectId(reported_by_user_id)})

                            if citizen and citizen.get("email"):
                                citizen_email = citizen.get("email")
                                complaint_id_str = str(complaint["_id"])
                                category = complaint.get("category", "General")
                                description = complaint.get("description", "")

                                # Send email notification
                                email_sent = send_complaint_resolved_email(
                                    recipient_email=citizen_email,
                                    complaint_id=complaint_id_str,
                                    category=category,
                                    description=description,
                                    resolution_date=datetime.utcnow()
                                )

                                if email_sent:
                                    emails_sent += 1
                                    # Mark email as sent
                                    complaints_collection.update_one(
                                        {"_id": complaint["_id"]},
                                        {"$set": {"email_notification_sent": True, "email_sent_at": datetime.utcnow()}}
                                    )
                                else:
                                    emails_failed += 1
                    except Exception as e:
                        print(f"❌ Email error for complaint {complaint['_id']}: {e}")
                        emails_failed += 1

            print(f"📧 Email notifications: {emails_sent} sent, {emails_failed} failed")

        # Update all selected complaints
        result = complaints_collection.update_many(
            {"_id": {"$in": complaint_ids}},
            {"$set": update_payload}
        )

        print(f"✅ Bulk updated {result.modified_count} complaints")

        response_message = f"Updated {result.modified_count} complaints"
        if new_status == "resolved" and emails_sent > 0:
            response_message += f" | {emails_sent} email notifications sent"

        return jsonify({
            "success": True,
            "message": response_message,
            "modified_count": result.modified_count,
            "emails_sent": emails_sent if new_status == "resolved" else 0
        })
    except Exception as e:
        print(f"⚠️ Error in bulk update: {e}")
        return jsonify({"error": str(e)}), 500

import requests

@app.route("/reverse-geocode", methods=["POST"])
def reverse_geocode():
    data = request.json or {}
    lat = data.get("latitude")
    lng = data.get("longitude")

    if not lat or not lng:
        return jsonify({"address": "Coordinates missing"})

    url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {
        "latlng": f"{lat},{lng}",
        "key": GOOGLE_MAPS_API_KEY
    }

    try:
        res = requests.get(url, params=params, timeout=5).json()

        # 🔥 LOG FULL RESPONSE
        print("GEOCODE RESPONSE:", res)

        if res.get("status") == "OK" and res.get("results"):
            return jsonify({
                "address": res["results"][0]["formatted_address"]
            })

        # ❌ Show Google error instead of hiding it
        return jsonify({
            "address": "Geocode failed",
            "status": res.get("status"),
            "error": res.get("error_message")
        })

    except Exception as e:
        print("Reverse geocode exception:", e)
        return jsonify({"address": "Exception occurred"})

def get_address_from_latlng(lat, lng):
    try:
        url = "https://maps.googleapis.com/maps/api/geocode/json"
        params = {
            "latlng": f"{lat},{lng}",
            "key": GOOGLE_MAPS_API_KEY
        }

        res = requests.get(url, params=params, timeout=5).json()

        if res.get("status") == "OK":
            for result in res["results"]:
                types = result.get("types", [])

                # Prefer street / premise level
                if (
                    "street_address" in types or
                    "route" in types or
                    "premise" in types or
                    "sublocality" in types
                ):
                    return result["formatted_address"]

            # fallback
            return res["results"][0]["formatted_address"]

    except Exception as e:
        print("Address fetch failed:", e)

    return "Location inside Pune (verified)"

@app.route("/api/complaint/update", methods=["POST"])
def update_complaint():
    data = request.json
    if not data or "id" not in data:
        return jsonify({"error": "Missing complaint ID"}), 400

    try:
        complaint_id = ObjectId(data["id"])
    except:
        return jsonify({"error": "Invalid complaint ID"}), 400

    # Fetch the complaint BEFORE updating to check previous status
    complaint = complaints_collection.find_one({"_id": complaint_id})
    if not complaint:
        return jsonify({"error": "Complaint not found"}), 404

    previous_status = complaint.get("status")
    new_status = data.get("status")

    update_payload = {
        "status": new_status,
        "assigned_officer": data.get("officer"),
        "updated_at": datetime.utcnow()
    }

    # Add resolution timestamp if status is changing to resolved
    if new_status == "resolved" and previous_status != "resolved":
        update_payload["resolved_at"] = datetime.utcnow()

    # Only add image if it was actually uploaded
    if data.get("after_image"):
        update_payload["after_image"] = data.get("after_image")

    # Update the complaint in database
    complaints_collection.update_one(
        {"_id": complaint_id},
        {"$set": update_payload}
    )

    # 🔥 EMAIL NOTIFICATION - Send email ONLY when status changes to "resolved"
    if new_status == "resolved" and previous_status != "resolved":
        print(f"📧 Status changed to RESOLVED - Triggering email notification")

        try:
            # Fetch citizen's email from database using reported_by user_id
            reported_by_user_id = complaint.get("reported_by")

            if reported_by_user_id:
                # Fetch user details
                citizen = users_collection.find_one({"_id": ObjectId(reported_by_user_id)})

                if citizen and citizen.get("email"):
                    citizen_email = citizen.get("email")
                    complaint_id_str = str(complaint_id)
                    category = complaint.get("category", "General")
                    description = complaint.get("description", "")
                    resolution_date = update_payload.get("resolved_at", datetime.utcnow())

                    print(f"📧 Sending resolution email to: {citizen_email}")

                    # Send email notification
                    email_sent = send_complaint_resolved_email(
                        recipient_email=citizen_email,
                        complaint_id=complaint_id_str,
                        category=category,
                        description=description,
                        resolution_date=resolution_date
                    )

                    if email_sent:
                        print(f"✅ Email notification sent successfully to {citizen_email}")
                        # Optionally store email sent status in database
                        complaints_collection.update_one(
                            {"_id": complaint_id},
                            {"$set": {"email_notification_sent": True, "email_sent_at": datetime.utcnow()}}
                        )
                    else:
                        print(f"⚠️ Failed to send email to {citizen_email}")
                        complaints_collection.update_one(
                            {"_id": complaint_id},
                            {"$set": {"email_notification_sent": False}}
                        )
                else:
                    print(f"⚠️ Citizen email not found for user_id: {reported_by_user_id}")
            else:
                print(f"⚠️ No reported_by user_id found in complaint")

        except Exception as e:
            # Email failure should NOT crash the application
            print(f"❌ Email notification error: {e}")
            print(f"⚠️ Complaint status updated successfully, but email notification failed")
            # Continue execution - complaint update was successful

    return jsonify({"message": "Complaint updated successfully"})

@app.route("/api/citizen/complaints/<user_id>")
def citizen_complaints(user_id):
    # Verify user is accessing their own complaints
    if 'user_id' not in session:
        return jsonify({"error": "Authentication required"}), 401

    if session['user_id'] != user_id:
        return jsonify({"error": "Unauthorized access"}), 403

    try:
        docs = complaints_collection.find({"reported_by": user_id}).sort("created_at", -1)

        result = []
        for c in docs:
            result.append({
                "id": str(c["_id"]),
                "category": c.get("category"),
                "description": c.get("description"),
                "status": c.get("status"),
                "constituency": c.get("constituency"),
                "address": c.get("address"),
                "created_at": c.get("created_at").strftime("%d %b %Y") if c.get("created_at") else "N/A",
                "priority": c.get("priority", "Medium"),
                "department_to_notify": c.get("department_to_notify", "General Administration")
            })
        return jsonify(result)
    except Exception as e:
        print(f"⚠️ Error fetching complaints: {e}")
        return jsonify({"error": "Failed to fetch complaints"}), 500

@app.route('/api/complaint/delete/<complaint_id>', methods=['DELETE'])
def delete_complaint(complaint_id):
    """
    Delete a complaint - only the user who created it can delete it
    """
    # Check authentication
    if 'user_id' not in session:
        return jsonify({"success": False, "error": "Authentication required"}), 401

    # Validate complaint_id format
    try:
        complaint_obj_id = ObjectId(complaint_id)
    except:
        return jsonify({"success": False, "error": "Invalid complaint ID"}), 400

    try:
        # Find the complaint first to verify ownership
        complaint = complaints_collection.find_one({"_id": complaint_obj_id})

        if not complaint:
            return jsonify({"success": False, "error": "Complaint not found"}), 404

        # Verify user owns this complaint
        if complaint.get("reported_by") != session['user_id']:
            return jsonify({"success": False, "error": "Unauthorized - you can only delete your own complaints"}), 403

        # Delete the complaint
        result = complaints_collection.delete_one({"_id": complaint_obj_id})

        if result.deleted_count > 0:
            print(f"✅ Complaint {complaint_id} deleted by user {session['user_id']}")
            return jsonify({"success": True, "message": "Complaint deleted successfully"})
        else:
            return jsonify({"success": False, "error": "Failed to delete complaint"}), 500

    except Exception as e:
        print(f"⚠️ Error deleting complaint: {e}")
        return jsonify({"success": False, "error": "Database error occurred"}), 500

@app.route('/api/get-profile/<user_id>', methods=['GET'])
def get_profile(user_id):
    """Get user profile data"""
    try:
        user_obj_id = ObjectId(user_id)
    except:
        return jsonify({"success": False, "error": "Invalid user ID"}), 400

    user = users_collection.find_one({"_id": user_obj_id})

    if not user:
        return jsonify({"success": False, "error": "User not found"}), 404

    return jsonify({
        "success": True,
        "name": user.get('name', ''),
        "email": user.get('email', ''),
        "constituency": user.get('constituency', ''),
        "phone": user.get('phone', ''),
        "profilePic": user.get('profilePic', '')
    })

@app.route('/api/update-profile', methods=['POST'])
def update_profile():
    """Update user profile information (constituency, phone, profilePic)"""
    try:
        data = request.json
        user_id = data.get('userId')

        if not user_id:
            return jsonify({"success": False, "error": "User ID is required"}), 400

        # Validate user_id format
        try:
            user_obj_id = ObjectId(user_id)
        except:
            return jsonify({"success": False, "error": "Invalid user ID format"}), 400

        # Check if user exists
        user = users_collection.find_one({"_id": user_obj_id})
        if not user:
            return jsonify({"success": False, "error": "User not found"}), 404

        # Prepare update data
        update_data = {}

        if 'constituency' in data and data.get('constituency'):
            update_data['constituency'] = data.get('constituency')

        if 'phone' in data and data.get('phone'):
            update_data['phone'] = data.get('phone')

        if 'profilePic' in data and data.get('profilePic'):
            update_data['profilePic'] = data.get('profilePic')

        # Update user document in MongoDB
        result = users_collection.update_one(
            {"_id": user_obj_id},
            {"$set": update_data}
        )

        if result.modified_count > 0 or result.matched_count > 0:
            print(f"✅ Profile updated for user {user_id}: {list(update_data.keys())}")
            return jsonify({"success": True, "message": "Profile updated successfully"})
        else:
            print(f"⚠️ No changes made to profile for user {user_id}")
            return jsonify({"success": True, "message": "No changes made"})

    except Exception as e:
        print(f"⚠️ Error updating profile: {e}")
        return jsonify({"success": False, "error": "Database error occurred"}), 500

# --------------------------------------------------
# AI CLASSIFICATION ENDPOINT (MANUAL RE-CLASSIFICATION)
# --------------------------------------------------

@app.route('/api/classify-complaint', methods=['POST'])
def reclassify_complaint():
    """
    Manual re-classification endpoint for ward admins
    Allows re-classifying an existing complaint using AI
    """
    data = request.json

    if not data or "complaint_id" not in data:
        return jsonify({"error": "Missing complaint_id"}), 400

    try:
        complaint_id = ObjectId(data["complaint_id"])
    except:
        return jsonify({"error": "Invalid complaint ID"}), 400

    # Fetch the complaint
    complaint = complaints_collection.find_one({"_id": complaint_id})
    if not complaint:
        return jsonify({"error": "Complaint not found"}), 404

    # Run AI classification
    try:
        ai_classification = classify_complaint(
            description=complaint.get("description", ""),
            location_type=data.get("location_type"),
            landmark=data.get("landmark")
        )

        # Update the complaint with new classification
        complaints_collection.update_one(
            {"_id": complaint_id},
            {"$set": {
                "category": ai_classification["category"],
                "priority": ai_classification["priority"],
                "estimated_days": ai_classification["estimated_days"],
                "urgency_reason": ai_classification["urgency_reason"],
                "department_to_notify": ai_classification["department_to_notify"],
                "confidence_score": ai_classification["confidence_score"],
                "reclassified_at": datetime.utcnow()
            }}
        )

        return jsonify({
            "message": "Complaint re-classified successfully",
            "classification": ai_classification
        })

    except Exception as e:
        return jsonify({"error": f"Classification failed: {str(e)}"}), 500

# --------------------------------------------------
# CITIZEN CHATBOT API
# --------------------------------------------------

@app.route('/api/chatbot', methods=['POST'])
def chatbot():
    """
    AI-powered chatbot for citizen assistance using Google Gemini
    Only available to users with 'citizen' role
    """
    # Check authentication
    if 'user_id' not in session:
        return jsonify({"error": "Authentication required"}), 401

    # Check if user is a citizen
    user = users_collection.find_one({"_id": ObjectId(session['user_id'])})
    if not user or user.get('role') != 'citizen':
        return jsonify({"error": "Chatbot is only available for citizens"}), 403

    data = request.json
    if not data or 'message' not in data:
        return jsonify({"error": "Message is required"}), 400

    user_message = data.get('message', '').strip()
    conversation_history = data.get('conversation_history', [])

    if not user_message:
        return jsonify({"error": "Message cannot be empty"}), 400

    try:
        # Import Google Gemini
        import google.generativeai as genai
        import os

        # Get Gemini API key from environment
        GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

        if not GEMINI_API_KEY:
            print("⚠️ GEMINI_API_KEY not configured in .env file")
            print(f"⚠️ Raw value from os.getenv: '{os.getenv('GEMINI_API_KEY', 'NOT_FOUND')}'")
            return jsonify({
                "response": "I apologize, but the AI chatbot service is currently unavailable. Please try again later or contact support.",
                "conversation_history": conversation_history
            }), 200

        # Configure Gemini
        print(f"🔑 Using Gemini API key: {GEMINI_API_KEY[:10]}...{GEMINI_API_KEY[-4:]}")
        genai.configure(api_key=GEMINI_API_KEY)
        print("✅ Gemini configured for chatbot")

        # Fetch user's complaints for context
        user_complaints = list(complaints_collection.find({
            "reported_by": user['email']
        }).sort("created_at", -1).limit(10))

        # Build context about user's complaints
        complaints_context = ""
        if user_complaints:
            complaints_context = "\n\n**User's Recent Complaints:**\n"
            for idx, c in enumerate(user_complaints, 1):
                status = c.get('status', 'pending')
                category = c.get('category', 'Unknown')
                created = c.get('created_at', datetime.utcnow())
                complaint_id = str(c.get('_id'))
                complaints_context += f"{idx}. Category: {category}, Status: {status}, Submitted: {created.strftime('%Y-%m-%d')}, ID: {complaint_id}\n"

        # System prompt for the chatbot
        system_prompt = f"""You are CivicBot, an AI assistant for CivicSphere - Pune Municipal Corporation's Smart City Citizen Grievance Redressal System.

**Your Role:**
- Help citizens understand how to use the CivicSphere platform
- Answer questions about complaint submission, categories, and status
- Explain the AI classification system and SLA policies
- Provide helpful, accurate information about PMC's grievance system

**Important Guidelines:**
- Be friendly, professional, and helpful
- Only discuss citizen-facing features (do NOT mention admin functionalities)
- Keep responses concise and actionable
- If asked about specific complaint status, refer to the user's complaint data below
- For technical issues, suggest contacting PMC support

**Complaint Categories:**
1. **Pothole** - Road damage, potholes, uneven surfaces
2. **Garbage** - Waste management, littering, overflowing bins
3. **Drainage** - Blocked drains, flooding, sewage issues
4. **Street Light** - Non-functional or damaged street lights
5. **Manhole** - Open manholes, damaged covers, safety hazards
6. **Other** - Any other civic issues

**SLA Policy:**
- All complaints must be resolved within 7 days
- Complaints older than 5 days are automatically escalated to PMC Admin
- High-priority issues receive urgent attention

**AI Classification System:**
- Complaints are automatically classified using AI
- Images are analyzed for severity using Google Gemini Vision API
- Priority levels: High, Medium, Low
- Severity scores: 0-100 (higher = more severe)

**Current User:** {user.get('name', 'Citizen')} ({user.get('email')})
**User's Constituency:** {user.get('constituency', 'Not specified')}
{complaints_context}

Answer the user's question helpfully and accurately."""

        # Build conversation content for Gemini
        conversation_text = system_prompt + "\n\n"

        # Add conversation history
        for msg in conversation_history[-10:]:  # Keep last 10 messages for context
            role = msg.get("role", "user")
            content = msg.get("content", "")

            # Format as conversation
            role_label = "ASSISTANT" if role == "assistant" else "USER"
            conversation_text += f"[{role_label}]: {content}\n\n"

        # Add current user message
        conversation_text += f"[USER]: {user_message}\n\n[ASSISTANT]: "

        # Create model instance
        print("🤖 [Chatbot] Creating Gemini model instance...")
        model = genai.GenerativeModel(
            model_name='gemini-2.5-flash',
            generation_config={
                'temperature': 0.7,
                'max_output_tokens': 500,
            }
        )

        # Call Google Gemini API
        print(f"🤖 [Chatbot] Sending request to Gemini API...")
        print(f"🤖 [Chatbot] User message: {user_message[:50]}...")
        response = model.generate_content(conversation_text)

        # Extract response text
        print(f"🤖 [Chatbot] Received response from Gemini")
        bot_response = response.text.strip()
        print(f"🤖 [Chatbot] Bot response: {bot_response[:100]}...")

        # Remove any role prefixes that Gemini might add
        if bot_response.startswith("[ASSISTANT]:"):
            bot_response = bot_response.replace("[ASSISTANT]:", "").strip()

        # Update conversation history
        conversation_history.append({
            "role": "user",
            "content": user_message
        })
        conversation_history.append({
            "role": "assistant",
            "content": bot_response
        })

        # Keep only last 20 messages to prevent session bloat
        if len(conversation_history) > 20:
            conversation_history = conversation_history[-20:]

        print(f"✅ [Chatbot] Response sent successfully")
        return jsonify({
            "response": bot_response,
            "conversation_history": conversation_history
        }), 200

    except Exception as e:
        print(f"❌ [Chatbot] Error occurred: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

        # Provide more specific error message
        error_message = "I apologize, but I encountered an error processing your request. Please try again."

        if "API key" in str(e).lower():
            error_message = "The chatbot service is temporarily unavailable due to API configuration issues. Please contact support."
            print("❌ [Chatbot] API key error detected")
        elif "quota" in str(e).lower() or "rate limit" in str(e).lower():
            error_message = "The chatbot service is experiencing high demand. Please try again in a moment."
            print("❌ [Chatbot] Rate limit/quota error detected")

        return jsonify({
            "response": error_message,
            "conversation_history": conversation_history
        }), 200

# --------------------------------------------------
# RUN SERVER
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
