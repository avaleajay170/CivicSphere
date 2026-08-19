"""
Image Severity Analyzer using Google Gemini Vision API
Analyzes complaint images to determine severity and prioritize issues
"""

import google.generativeai as genai
import base64
import json
import os
from typing import Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyB3KbTVT6RO56GXDB0xGzF5eCXdXDxUyaY")

# Initialize Gemini
genai.configure(api_key=GEMINI_API_KEY)

def analyze_complaint_image(image_base64: str, description: str = "") -> Dict:
    """
    Analyze a complaint image using Gemini Vision API to determine severity

    Args:
        image_base64: Base64 encoded image string (with or without data URI prefix)
        description: Optional text description of the complaint

    Returns:
        Dictionary containing:
        - severity_score: Integer 0-100 (100 = most severe)
        - severity_level: String ("Critical", "High", "Medium", "Low")
        - safety_hazard: Boolean
        - urgency: String ("Immediate", "Urgent", "Normal", "Low")
        - analysis: String explanation of the severity assessment
        - recommended_priority: String ("High", "Medium", "Low")
    """

    try:
        # Remove data URI prefix if present
        if "base64," in image_base64:
            image_base64 = image_base64.split("base64,")[1]

        # Decode base64 to bytes
        image_bytes = base64.b64decode(image_base64)

        # Create the prompt for Gemini
        prompt = f"""
You are an AI assistant for Pune Municipal Corporation analyzing civic complaint images.

Analyze this image and provide a severity assessment for the civic issue shown.

Consider these factors:
1. **Safety Hazards**: Open manholes, electrical hazards, structural damage, sharp objects
2. **Scale of Problem**: Size of pothole, amount of garbage, extent of flooding/waterlogging
3. **Public Impact**: Road blockages, health hazards, accessibility issues, traffic obstructions
4. **Urgency Indicators**: Active leaks, exposed wiring, immediate danger, environmental hazards

{f"Complaint Description: {description}" if description else ""}

Provide your analysis in the following JSON format:
{{
    "severity_score": <integer 0-100, where 100 is most severe>,
    "severity_level": "<Critical|High|Medium|Low>",
    "safety_hazard": <true|false>,
    "urgency": "<Immediate|Urgent|Normal|Low>",
    "analysis": "<brief explanation of severity assessment>",
    "recommended_priority": "<High|Medium|Low>",
    "issue_type": "<brief categorization of the issue>",
    "estimated_resolution_days": <integer days needed>
}}

Severity Score Guidelines:
- 90-100: Critical (immediate danger, major safety hazard)
- 70-89: High (significant issue, urgent attention needed)
- 40-69: Medium (moderate issue, should be addressed soon)
- 0-39: Low (minor issue, can be scheduled normally)

Respond ONLY with valid JSON, no additional text.
"""

        # Create model instance
        model = genai.GenerativeModel('gemini-2.5-flash')

        # Generate content with image
        response = model.generate_content([
            prompt,
            {
                'mime_type': 'image/jpeg',
                'data': image_bytes
            }
        ])

        # Parse the response
        response_text = response.text.strip()

        # Remove markdown code blocks if present
        if response_text.startswith("```json"):
            response_text = response_text.replace("```json", "").replace("```", "").strip()
        elif response_text.startswith("```"):
            response_text = response_text.replace("```", "").strip()

        # Parse JSON response
        analysis_result = json.loads(response_text)

        # Validate and ensure all required fields
        result = {
            "severity_score": int(analysis_result.get("severity_score", 50)),
            "severity_level": analysis_result.get("severity_level", "Medium"),
            "safety_hazard": bool(analysis_result.get("safety_hazard", False)),
            "urgency": analysis_result.get("urgency", "Normal"),
            "analysis": analysis_result.get("analysis", "Image analysis completed"),
            "recommended_priority": analysis_result.get("recommended_priority", "Medium"),
            "issue_type": analysis_result.get("issue_type", "General civic issue"),
            "estimated_resolution_days": int(analysis_result.get("estimated_resolution_days", 5))
        }

        print(f"✅ Image severity analysis completed: Score={result['severity_score']}, Level={result['severity_level']}")
        return result

    except json.JSONDecodeError as e:
        print(f"⚠️ JSON parsing error in Gemini response: {e}")
        print(f"Response text: {response_text}")
        return get_fallback_analysis()
    except Exception as e:
        print(f"⚠️ Error analyzing image with Gemini: {e}")
        return get_fallback_analysis()

def get_fallback_analysis() -> Dict:
    """
    Return a default medium-severity analysis when image analysis fails
    """
    return {
        "severity_score": 50,
        "severity_level": "Medium",
        "safety_hazard": False,
        "urgency": "Normal",
        "analysis": "Image analysis unavailable - using default severity",
        "recommended_priority": "Medium",
        "issue_type": "General civic issue",
        "estimated_resolution_days": 5
    }

def get_severity_badge_color(severity_level: str) -> str:
    """
    Get color code for severity badge display
    """
    colors = {
        "Critical": "#b71c1c",  # Dark red
        "High": "#e74c3c",      # Red
        "Medium": "#f39c12",    # Orange
        "Low": "#95a5a6"        # Gray
    }
    return colors.get(severity_level, "#95a5a6")
