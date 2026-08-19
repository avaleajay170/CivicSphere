"""
Email Service Module for CivicSphere
Handles email notifications for complaint resolution
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Email configuration from environment variables
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
SENDER_NAME = os.getenv("SENDER_NAME", "Pune Municipal Corporation")

def send_email(recipient_email: str, subject: str, body_html: str, body_text: str = None) -> bool:
    """
    Send an email using SMTP
    
    Args:
        recipient_email: Email address of the recipient
        subject: Email subject line
        body_html: HTML content of the email
        body_text: Plain text fallback (optional)
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    
    # Validate email configuration
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print("⚠️ Email credentials not configured in .env file")
        print("   Please set SENDER_EMAIL and SENDER_PASSWORD")
        return False
    
    try:
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = f"{SENDER_NAME} <{SENDER_EMAIL}>"
        message["To"] = recipient_email
        
        # Add plain text version (fallback)
        if body_text:
            part1 = MIMEText(body_text, "plain")
            message.attach(part1)
        
        # Add HTML version
        part2 = MIMEText(body_html, "html")
        message.attach(part2)
        
        # Connect to SMTP server and send email
        print(f"📧 Connecting to SMTP server: {SMTP_SERVER}:{SMTP_PORT}")
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()  # Secure the connection
            print(f"🔐 Logging in as: {SENDER_EMAIL}")
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            print(f"📤 Sending email to: {recipient_email}")
            server.send_message(message)
        
        print(f"✅ Email sent successfully to {recipient_email}")
        return True
        
    except smtplib.SMTPAuthenticationError:
        print(f"❌ SMTP Authentication failed - Check email credentials")
        return False
    except smtplib.SMTPException as e:
        print(f"❌ SMTP error occurred: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error sending email: {e}")
        return False


def send_complaint_resolved_email(recipient_email: str, complaint_id: str, 
                                  category: str = None, description: str = None,
                                  resolution_date: datetime = None) -> bool:
    """
    Send a professional email notification when a complaint is resolved
    
    Args:
        recipient_email: Citizen's email address
        complaint_id: Unique complaint ID
        category: Complaint category (optional)
        description: Brief description (optional)
        resolution_date: Date when resolved (optional)
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    
    subject = "Complaint Resolved – Civic Support System"
    
    # Format resolution date
    if resolution_date:
        resolved_date_str = resolution_date.strftime("%d %B %Y at %I:%M %p")
    else:
        resolved_date_str = datetime.utcnow().strftime("%d %B %Y at %I:%M %p")
    
    # HTML email body
    body_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
            }}
            .header {{
                background: linear-gradient(135deg, #8e2157 0%, #a52a6a 100%);
                color: white;
                padding: 30px;
                text-align: center;
                border-radius: 10px 10px 0 0;
            }}
            .header h1 {{
                margin: 0;
                font-size: 24px;
            }}
            .content {{
                background: #ffffff;
                padding: 30px;
                border: 1px solid #e0e0e0;
                border-top: none;
            }}
            .success-badge {{
                background: #10b981;
                color: white;
                padding: 10px 20px;
                border-radius: 25px;
                display: inline-block;
                font-weight: bold;
                margin: 20px 0;
            }}
            .complaint-details {{
                background: #f8f9fa;
                padding: 20px;
                border-left: 4px solid #8e2157;
                margin: 20px 0;
                border-radius: 5px;
            }}
            .complaint-details p {{
                margin: 8px 0;
            }}
            .complaint-details strong {{
                color: #8e2157;
            }}
            .footer {{
                background: #f8f9fa;
                padding: 20px;
                text-align: center;
                border-radius: 0 0 10px 10px;
                font-size: 12px;
                color: #666;
            }}
            .button {{
                background: #8e2157;
                color: white;
                padding: 12px 30px;
                text-decoration: none;
                border-radius: 5px;
                display: inline-block;
                margin: 20px 0;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🏛️ Pune Municipal Corporation</h1>
            <p style="margin: 5px 0 0 0; font-size: 14px;">Civic Support System</p>
        </div>
        
        <div class="content">
            <div class="success-badge">
                ✅ COMPLAINT RESOLVED
            </div>
            
            <h2 style="color: #8e2157;">Dear Citizen,</h2>
            
            <p>We are pleased to inform you that your complaint has been successfully resolved by our team.</p>
            
            <div class="complaint-details">
                <p><strong>Complaint ID:</strong> {complaint_id}</p>
                {f'<p><strong>Category:</strong> {category}</p>' if category else ''}
                {f'<p><strong>Description:</strong> {description[:100]}...</p>' if description else ''}
                <p><strong>Resolution Date:</strong> {resolved_date_str}</p>
                <p><strong>Status:</strong> <span style="color: #10b981; font-weight: bold;">RESOLVED</span></p>
            </div>
            
            <p>Thank you for using the CivicSphere platform to report civic issues. Your active participation helps us maintain and improve our city's infrastructure and services.</p>
            
            <p>If you have any questions or concerns regarding this resolution, please feel free to contact us.</p>
            
            <p style="margin-top: 30px;">
                <strong>Best regards,</strong><br>
                Pune Municipal Corporation<br>
                Civic Support Team
            </p>
        </div>
        
        <div class="footer">
            <p>This is an automated notification from CivicSphere - Smart City Citizen Grievance Redressal System</p>
            <p>© {datetime.utcnow().year} Pune Municipal Corporation. All rights reserved.</p>
        </div>
    </body>
    </html>
    """
    
    # Plain text fallback
    body_text = f"""
    Pune Municipal Corporation - Civic Support System
    
    COMPLAINT RESOLVED
    
    Dear Citizen,
    
    We are pleased to inform you that your complaint has been successfully resolved by our team.
    
    Complaint Details:
    - Complaint ID: {complaint_id}
    {f'- Category: {category}' if category else ''}
    {f'- Description: {description[:100]}...' if description else ''}
    - Resolution Date: {resolved_date_str}
    - Status: RESOLVED
    
    Thank you for using the CivicSphere platform to report civic issues.
    
    Best regards,
    Pune Municipal Corporation
    Civic Support Team
    
    ---
    This is an automated notification from CivicSphere
    © {datetime.utcnow().year} Pune Municipal Corporation
    """
    
    return send_email(recipient_email, subject, body_html, body_text)


def test_email_configuration() -> bool:
    """
    Test email configuration by sending a test email to the sender
    
    Returns:
        bool: True if test email sent successfully
    """
    if not SENDER_EMAIL:
        print("❌ SENDER_EMAIL not configured")
        return False
    
    subject = "CivicSphere Email Test"
    body_html = "<h1>Email Configuration Test</h1><p>If you receive this, your email configuration is working correctly!</p>"
    body_text = "Email Configuration Test - If you receive this, your email configuration is working correctly!"
    
    return send_email(SENDER_EMAIL, subject, body_html, body_text)

