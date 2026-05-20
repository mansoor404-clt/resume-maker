"""
Utility functions for ResumeAI application
Helper functions for common operations
"""

import os
import json
from datetime import datetime, timedelta
from functools import wraps
from flask import session, redirect, url_for, jsonify
import hashlib
import secrets

# ============================================
# DECORATORS
# ============================================

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return decorated_function


def api_login_required(f):
    """Decorator to require login for API endpoints"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function


def api_error_handler(f):
    """Decorator for error handling in API"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    return decorated_function


# ============================================
# FILE UTILITIES
# ============================================

def allowed_file(filename, allowed_extensions=None):
    """Check if file has allowed extension"""
    if allowed_extensions is None:
        allowed_extensions = {'pdf', 'jpg', 'jpeg', 'png', 'docx', 'doc'}
    
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions


def get_file_size_mb(file_size_bytes):
    """Convert bytes to MB"""
    return file_size_bytes / (1024 * 1024)


def generate_filename(original_filename):
    """Generate secure filename with timestamp"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    random_str = secrets.token_hex(8)
    ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else ''
    return f"{timestamp}_{random_str}.{ext}"


# ============================================
# TEXT PROCESSING
# ============================================

def clean_text(text):
    """Clean and normalize text"""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Remove special characters but keep structure
    text = text.replace('\n', ' ').replace('\r', '')
    
    return text.strip()


def extract_email_from_text(text):
    """Extract email address from text"""
    import re
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    matches = re.findall(email_pattern, text)
    return matches[0] if matches else None


def extract_phone_from_text(text):
    """Extract phone number from text"""
    import re
    phone_patterns = [
        r'\+?1?\(?[0-9]{3}\)?[\s.-]?[0-9]{3}[\s.-]?[0-9]{4}',
        r'^\+[0-9]{1,3}\s?[0-9]{6,14}$'
    ]
    for pattern in phone_patterns:
        matches = re.findall(pattern, text)
        if matches:
            return matches[0]
    return None


# ============================================
# VALIDATION
# ============================================

def validate_email(email):
    """Validate email format"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_password(password):
    """Validate password strength"""
    # Minimum 8 chars, at least 1 uppercase, 1 lowercase, 1 digit
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter"
    if not any(c.islower() for c in password):
        return False, "Password must contain at least one lowercase letter"
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one digit"
    return True, "Password is strong"


# ============================================
# JSON UTILITIES
# ============================================

def serialize_resume(resume_data):
    """Serialize resume data for JSON storage"""
    if isinstance(resume_data, dict):
        return json.dumps(resume_data)
    return resume_data


def deserialize_resume(resume_json):
    """Deserialize resume data from JSON"""
    if isinstance(resume_json, str):
        return json.loads(resume_json)
    return resume_json


def create_resume_dict(personal_info=None, summary="", experience=None, 
                      education=None, skills=None, projects=None):
    """Create standard resume dictionary"""
    return {
        'personal': personal_info or {},
        'summary': summary,
        'experience': experience or [],
        'education': education or [],
        'skills': skills or [],
        'projects': projects or []
    }


# ============================================
# DATE UTILITIES
# ============================================

def get_timestamp():
    """Get current timestamp"""
    return datetime.now().isoformat()


def get_readable_date(date_obj):
    """Format date for display"""
    if isinstance(date_obj, str):
        date_obj = datetime.fromisoformat(date_obj)
    return date_obj.strftime('%B %d, %Y')


def calculate_experience_years(start_date, end_date=None):
    """Calculate years of experience"""
    if isinstance(start_date, str):
        start_date = datetime.fromisoformat(start_date)
    
    end = datetime.now() if end_date is None else end_date
    if isinstance(end, str):
        end = datetime.fromisoformat(end)
    
    return (end - start_date).days / 365.25


# ============================================
# HASHING & SECURITY
# ============================================

def hash_file(file_path):
    """Generate SHA256 hash of file"""
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            sha256.update(chunk)
    return sha256.hexdigest()


def generate_token(length=32):
    """Generate secure random token"""
    return secrets.token_urlsafe(length)


# ============================================
# STATS & ANALYTICS
# ============================================

def calculate_ats_percentage(issues, max_issues=10):
    """Calculate ATS score from issues"""
    if max_issues == 0:
        return 100
    score = (1 - len(issues) / max_issues) * 100
    return max(0, min(100, int(score)))


def count_resume_completeness(resume_data):
    """Calculate resume completeness percentage"""
    max_points = 0
    actual_points = 0
    
    # Personal info (20%)
    personal = resume_data.get('personal', {})
    personal_fields = ['fullName', 'email', 'phone']
    max_points += len(personal_fields)
    actual_points += sum(1 for field in personal_fields if personal.get(field))
    
    # Summary (10%)
    max_points += 1
    actual_points += 1 if resume_data.get('summary') else 0
    
    # Experience (30%)
    experience = resume_data.get('experience', [])
    max_points += 3
    actual_points += min(3, len(experience))
    
    # Education (20%)
    education = resume_data.get('education', [])
    max_points += 2
    actual_points += min(2, len(education))
    
    # Skills (20%)
    skills = resume_data.get('skills', [])
    max_points += 2
    actual_points += 1 if skills else 0
    actual_points += 1 if len(skills) >= 5 else 0
    
    if max_points == 0:
        return 0
    
    percentage = (actual_points / max_points) * 100
    return int(percentage)


# ============================================
# TEMPLATE UTILITIES
# ============================================

def get_template_categories():
    """Get available template categories"""
    return {
        'modern': 'Modern & Clean',
        'classic': 'Classic & Professional',
        'creative': 'Creative & Bold',
        'minimal': 'Minimal & Simple',
        'tech': 'Tech Focused',
        'business': 'Business Executive'
    }


def get_color_schemes():
    """Get available color schemes"""
    return {
        'blue': '#3b82f6',
        'indigo': '#6366f1',
        'purple': '#a855f7',
        'navy': '#001f3f',
        'black': '#000000',
        'gray': '#6b7280'
    }


# ============================================
# RECOMMENDATION UTILITIES
# ============================================

def profile_to_keywords(profile):
    """Convert user profile to keywords"""
    keywords = []
    
    if profile.get('role'):
        keywords.append(profile['role'].lower())
    
    if profile.get('skills'):
        if isinstance(profile['skills'], list):
            keywords.extend([s.lower() for s in profile['skills']])
        else:
            keywords.append(str(profile['skills']).lower())
    
    if profile.get('industry'):
        keywords.append(profile['industry'].lower())
    
    if profile.get('experience_level'):
        keywords.append(profile['experience_level'].lower())
    
    return keywords


# ============================================
# EXPORT UTILITIES
# ============================================

def generate_resume_pdf_placeholder(resume_data):
    """Placeholder for PDF generation (use reportlab in production)"""
    return {
        'status': 'pdf_generation_in_progress',
        'filename': 'resume.pdf',
        'data': resume_data
    }


def export_resume_json(resume_data):
    """Export resume as JSON"""
    return json.dumps(resume_data, indent=2)


def export_resume_text(resume_data):
    """Export resume as plain text"""
    text = []
    
    # Personal Info
    personal = resume_data.get('personal', {})
    text.append(f"{personal.get('fullName', 'Your Name')}".upper())
    text.append(f"{personal.get('email', '')} | {personal.get('phone', '')}")
    text.append("")
    
    # Summary
    if resume_data.get('summary'):
        text.append("PROFESSIONAL SUMMARY")
        text.append(resume_data['summary'])
        text.append("")
    
    # Experience
    if resume_data.get('experience'):
        text.append("EXPERIENCE")
        for exp in resume_data['experience']:
            text.append(f"{exp.get('jobTitle', '')} at {exp.get('company', '')}")
            text.append(f"{exp.get('startDate', '')} - {exp.get('endDate', '')}")
            if exp.get('description'):
                text.append(f"- {exp['description']}")
            text.append("")
    
    # Education
    if resume_data.get('education'):
        text.append("EDUCATION")
        for edu in resume_data['education']:
            text.append(f"{edu.get('degree', '')} in {edu.get('field', '')}")
            text.append(f"{edu.get('school', '')} - {edu.get('year', '')}")
            text.append("")
    
    # Skills
    if resume_data.get('skills'):
        text.append("SKILLS")
        text.append(", ".join(resume_data['skills']))
        text.append("")
    
    return "\n".join(text)
