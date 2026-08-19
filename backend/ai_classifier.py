"""
AI-Powered Complaint Classification Service
Uses Google Gemini API to intelligently classify civic complaints
"""

import os
import json
import google.generativeai as genai
from typing import Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Gemini client
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
gemini_configured = False
if GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        gemini_configured = True
        print("✅ Gemini client initialized successfully for AI classification")
        print(f"✅ Using Gemini API key: {GEMINI_API_KEY[:10]}...{GEMINI_API_KEY[-4:]}")
    except Exception as e:
        print(f"⚠️ Failed to initialize Gemini client: {e}")
        print("⚠️ AI classification will use fallback mode")
        gemini_configured = False
else:
    print("⚠️ GEMINI_API_KEY not configured")
    print("⚠️ AI classification will use fallback mode")
    print("⚠️ Get your API key from: https://aistudio.google.com/app/apikey")

# Classification prompt template
CLASSIFICATION_PROMPT = """You are an AI classification engine for CivicSphere, a Smart City Citizen Grievance Redressal System operated by Pune Municipal Corporation.

Your task is to analyze a civic complaint and return a structured JSON response for automated triage and routing.

**Input Data:**
- Complaint Description: "{description}"
- Location Type (if available): "{location_type}"
- Nearby Landmark (if available): "{landmark}"

**Required Analysis Tasks:**

1. **Category Classification** - Assign EXACTLY ONE category from this list (case-sensitive):
   - `Pothole`
   - `Garbage`
   - `Drainage`
   - `Street Light`
   - `Manhole`
   - `Other`

2. **Priority Assignment** - Determine priority level (must be one of: `High`, `Medium`, `Low`) based on these criteria:
   - **High**: Safety hazards (open manholes, major potholes on arterial roads), near critical infrastructure (hospitals, schools), heavy traffic zones, major water leaks, electrical hazards
   - **Medium**: Residential area inconvenience, moderate infrastructure damage, localized issues affecting multiple residents, non-critical drainage problems
   - **Low**: Minor cosmetic issues, low-traffic areas, non-urgent maintenance, isolated complaints

3. **Estimated Resolution Time** - Provide an integer representing number of days:
   - High priority: 1-2 days
   - Medium priority: 3-5 days
   - Low priority: 5-7 days

4. **Urgency Justification** - Write a concise reason (maximum 15 words) explaining why this priority level was assigned. Focus on impact and risk.

5. **Department Assignment** - Route to EXACTLY ONE appropriate PMC department:
   - `Road Department` (potholes, road damage, pavement issues)
   - `Water Department` (water supply, leaks, pipe bursts)
   - `Sanitation Department` (garbage collection, waste management, cleanliness)
   - `Electrical Department` (street lights, electrical hazards)
   - `Drainage Department` (drainage blockages, sewage issues, manholes)
   - `Traffic Control Department` (traffic signals, road safety markings)
   - `General Administration` (complaints that don't fit other categories)

6. **Confidence Score** - Provide a decimal value between 0.0 and 1.0 indicating classification confidence:
   - 0.8-1.0: Clear, detailed complaint with specific location and issue
   - 0.5-0.79: Moderate clarity, some details missing
   - 0.0-0.49: Vague or ambiguous complaint

**Critical Output Requirements:**
- Return ONLY valid JSON with no additional text, explanations, or commentary
- Do NOT include markdown code fences (no ``` or ```json)
- Do NOT include any text before or after the JSON object
- Use double quotes for all string values
- Ensure all six fields are populated with appropriate data types
- The JSON must be parseable by `JSON.parse()` without errors

**Exact JSON Structure (copy this format exactly):**
{{
  "category": "",
  "priority": "",
  "estimated_days": 0,
  "urgency_reason": "",
  "department_to_notify": "",
  "confidence_score": 0.0
}}

**Example Valid Response:**
{{
  "category": "Pothole",
  "priority": "High",
  "estimated_days": 2,
  "urgency_reason": "Major pothole on arterial road near school zone",
  "department_to_notify": "Road Department",
  "confidence_score": 0.92
}}

Now analyze the complaint and return ONLY the JSON response."""


def classify_complaint(
    description: str,
    location_type: Optional[str] = None,
    landmark: Optional[str] = None
) -> Dict:
    """
    Classify a complaint using AI/LLM

    Args:
        description: The complaint description text
        location_type: Optional location type (e.g., "residential", "commercial")
        landmark: Optional nearby landmark

    Returns:
        Dictionary containing classification results with keys:
        - category: str
        - priority: str
        - estimated_days: int
        - urgency_reason: str
        - department_to_notify: str
        - confidence_score: float
    """

    if not gemini_configured:
        # Fallback to rule-based classification if API key not available
        print("⚠️ Gemini not configured, using fallback classification")
        return fallback_classification(description)

    try:
        # Format the prompt with actual data
        prompt = CLASSIFICATION_PROMPT.format(
            description=description,
            location_type=location_type or "Not specified",
            landmark=landmark or "Not specified"
        )

        # Create Gemini model instance
        model = genai.GenerativeModel(
            model_name='gemini-2.5-flash',
            generation_config={
                'temperature': 0.3,  # Lower temperature for more consistent classification
                'max_output_tokens': 500,
            }
        )

        # Call Gemini API
        print(f"🤖 [AI Classifier] Calling Gemini API for complaint classification...")
        response = model.generate_content(prompt)

        # Extract response text
        response_text = response.text.strip()
        print(f"📝 [AI Classifier] Raw response: {response_text[:100]}...")

        # Remove any markdown code fences if present
        if response_text.startswith("```json"):
            response_text = response_text.replace("```json", "").replace("```", "").strip()
        elif response_text.startswith("```"):
            lines = response_text.split("\n")
            response_text = "\n".join(lines[1:-1]) if len(lines) > 2 else response_text

        # Parse JSON response
        classification = json.loads(response_text)

        # Validate required fields
        required_fields = ["category", "priority", "estimated_days", "urgency_reason", "department_to_notify", "confidence_score"]
        for field in required_fields:
            if field not in classification:
                raise ValueError(f"Missing required field: {field}")

        print(f"✅ [AI Classifier] Classification successful:")
        print(f"   - Category: {classification['category']}")
        print(f"   - Priority: {classification['priority']}")
        print(f"   - Department: {classification['department_to_notify']}")
        print(f"   - Confidence: {classification['confidence_score']}")

        return classification

    except json.JSONDecodeError as e:
        print(f"⚠️ [AI Classifier] JSON parsing error: {e}")
        print(f"⚠️ [AI Classifier] Response text: {response_text}")
        # Fallback to rule-based classification
        return fallback_classification(description)
    except Exception as e:
        print(f"⚠️ [AI Classifier] AI classification failed: {e}")
        # Fallback to rule-based classification
        return fallback_classification(description)


def fallback_classification(description: str) -> Dict:
    """
    Simple rule-based classification fallback when AI is unavailable
    """
    description_lower = description.lower()
    
    # Category detection
    if any(word in description_lower for word in ["pothole", "road", "crack", "pavement"]):
        category = "Pothole"
        department = "Road Department"
    elif any(word in description_lower for word in ["garbage", "trash", "waste", "litter", "dump"]):
        category = "Garbage"
        department = "Sanitation Department"
    elif any(word in description_lower for word in ["drain", "sewage", "overflow", "clog"]):
        category = "Drainage"
        department = "Drainage Department"
    elif any(word in description_lower for word in ["light", "lamp", "street light", "bulb"]):
        category = "Street Light"
        department = "Electrical Department"
    elif any(word in description_lower for word in ["manhole", "open manhole", "cover"]):
        category = "Manhole"
        department = "Drainage Department"
    else:
        category = "Other"
        department = "General Administration"
    
    # Priority detection (simple heuristic)
    if any(word in description_lower for word in ["urgent", "danger", "hazard", "emergency", "major"]):
        priority = "High"
        estimated_days = 2
    elif any(word in description_lower for word in ["moderate", "medium", "several"]):
        priority = "Medium"
        estimated_days = 4
    else:
        priority = "Low"
        estimated_days = 6
    
    return {
        "category": category,
        "priority": priority,
        "estimated_days": estimated_days,
        "urgency_reason": "Automated classification based on keywords",
        "department_to_notify": department,
        "confidence_score": 0.6
    }

