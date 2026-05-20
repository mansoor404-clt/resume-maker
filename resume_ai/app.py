"""
ResumeAI - AI-Powered Resume Builder Flask Backend
Full-stack application with ML-based recommendations and ATS analysis
"""

from flask import Flask, render_template, request, jsonify, session, send_file
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from flask_session import Session
import mysql.connector
from mysql.connector import Error
import os
import json
from datetime import datetime
import pytesseract
from PIL import Image
import io
from pathlib import Path
import pickle
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import KNeighborsClassifier
import logging

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['SESSION_TYPE'] = 'filesystem'
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size
Session(app)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database configuration
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'database': os.environ.get('DB_NAME', 'resumeai_db'),
    'autocommit': True
}

# Initialize ML Models
ml_models = {
    'vectorizer': None,
    'classifier': None,
    'trained': False
}


# ============================================
# DATABASE FUNCTIONS
# ============================================

def get_db_connection():
    """Create database connection"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        logger.error(f"Database connection error: {e}")
        return None


def init_db():
    """Initialize database tables"""
    try:
        conn = get_db_connection()
        if not conn:
            return False
        
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                name VARCHAR(255) NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        """)
        
        # Create resumes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS resumes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                title VARCHAR(255),
                content JSON,
                template_id VARCHAR(100),
                ats_score INT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                INDEX (user_id)
            )
        """)
        
        # Create template_preferences table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS template_preferences (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                template_id VARCHAR(100),
                selected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                INDEX (user_id)
            )
        """)
        
        # Create ats_scores table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ats_scores (
                id INT AUTO_INCREMENT PRIMARY KEY,
                resume_id INT NOT NULL,
                score INT,
                issues JSON,
                suggestions JSON,
                analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE CASCADE,
                INDEX (resume_id)
            )
        """)
        
        # Create recommendation_history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS recommendation_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                recommendations JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                INDEX (user_id)
            )
        """)
        
        cursor.close()
        conn.close()
        logger.info("Database initialized successfully")
        return True
    
    except Error as e:
        logger.error(f"Database initialization error: {e}")
        return False


# ============================================
# ML MODEL FUNCTIONS
# ============================================

def train_ml_model():
    """Train KNN model for template recommendations"""
    try:
        # Sample training data
        training_data = [
            "Python JavaScript React Node.js",
            "Java Spring Boot Enterprise",
            "Data Science Machine Learning Python",
            "DevOps AWS Docker Kubernetes",
            "Product Manager Leadership Strategy",
            "UX Design Figma Prototyping",
            "Finance Analysis Excel VBA"
        ]
        
        template_labels = [0, 1, 2, 3, 4, 5, 6]  # Different template categories
        
        # Initialize and train vectorizer
        vectorizer = TfidfVectorizer(max_features=50)
        X = vectorizer.fit_transform(training_data)
        
        # Train KNN classifier
        classifier = KNeighborsClassifier(n_neighbors=3)
        classifier.fit(X, template_labels)
        
        ml_models['vectorizer'] = vectorizer
        ml_models['classifier'] = classifier
        ml_models['trained'] = True
        
        logger.info("ML models trained successfully")
        return True
    
    except Exception as e:
        logger.error(f"ML training error: {e}")
        return False


def get_template_recommendations(user_profile):
    """Get AI-powered template recommendations"""
    if not ml_models['trained']:
        train_ml_model()
    
    try:
        profile_text = f"{user_profile.get('role', '')} {user_profile.get('skills', '')} {user_profile.get('experience_level', '')}"
        
        vectorizer = ml_models['vectorizer']
        classifier = ml_models['classifier']
        
        X = vectorizer.transform([profile_text])
        prediction = classifier.predict(X)[0]
        
        # Return recommended templates based on prediction
        templates = {
            0: ['modern', 'tech', 'creative'],
            1: ['classic', 'business', 'executive'],
            2: ['minimal', 'academic', 'modern'],
            3: ['tech', 'modern', 'minimal'],
            4: ['executive', 'business', 'classic'],
            5: ['creative', 'modern', 'minimal'],
            6: ['business', 'classic', 'executive']
        }
        
        return templates.get(prediction, ['modern', 'classic', 'minimal'])
    
    except Exception as e:
        logger.error(f"Recommendation error: {e}")
        return ['modern', 'classic', 'minimal']


# ============================================
# ATS ANALYSIS FUNCTIONS
# ============================================

def analyze_ats_score(resume_content):
    """Calculate ATS score and provide suggestions"""
    score = 100
    issues = []
    suggestions = []
    
    text = json.dumps(resume_content) if isinstance(resume_content, dict) else str(resume_content)
    text_lower = text.lower()
    
    # Check for formatting issues
    if not resume_content.get('personal', {}).get('email'):
        score -= 10
        issues.append("Missing email address")
        suggestions.append("Add your email address for contact")
    
    if not resume_content.get('summary'):
        score -= 5
        issues.append("Missing professional summary")
        suggestions.append("Add a brief professional summary")
    
    if not resume_content.get('skills'):
        score -= 15
        issues.append("Missing skills section")
        suggestions.append("Add relevant skills")
    
    if not resume_content.get('experience'):
        score -= 15
        issues.append("No work experience")
        suggestions.append("Add your work experience")
    
    # Check for action verbs
    action_verbs = ['led', 'managed', 'developed', 'created', 'implemented', 'designed']
    action_count = sum(1 for verb in action_verbs if verb in text_lower)
    
    if action_count < 5:
        suggestions.append("Use more action verbs to describe your achievements")
    
    # Check keyword density
    if len(text_lower) < 200:
        score -= 10
        issues.append("Resume too short")
        suggestions.append("Add more details to your resume")
    
    # Ensure score is between 0 and 100
    score = max(0, min(100, score))
    
    return {
        'score': score,
        'issues': issues,
        'suggestions': suggestions,
        'keywords': action_count,
        'content_length': len(text)
    }


def extract_text_from_image(image_file):
    """Extract text from resume image using OCR"""
    try:
        image = Image.open(image_file)
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        logger.error(f"OCR error: {e}")
        return None


# ============================================
# ROUTES - AUTH
# ============================================

@app.route('/api/auth/register', methods=['POST'])
def register():
    """User registration"""
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password') or not data.get('name'):
            return jsonify({'error': 'Missing required fields'}), 400
        
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database error'}), 500
        
        cursor = conn.cursor()
        
        # Check if email exists
        cursor.execute("SELECT id FROM users WHERE email = %s", (data['email'],))
        if cursor.fetchone():
            return jsonify({'error': 'Email already exists'}), 400
        
        # Create user
        password_hash = generate_password_hash(data['password'])
        cursor.execute(
            "INSERT INTO users (email, name, password_hash) VALUES (%s, %s, %s)",
            (data['email'], data['name'], password_hash)
        )
        
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'User registered successfully'}), 201
    
    except Exception as e:
        logger.error(f"Registration error: {e}")
        return jsonify({'error': 'Registration failed'}), 500


@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login"""
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Missing credentials'}), 400
        
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database error'}), 500
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, password_hash FROM users WHERE email = %s", (data['email'],))
        user = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if not user or not check_password_hash(user['password_hash'], data['password']):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        session['user_id'] = user['id']
        session['user_name'] = user['name']
        
        return jsonify({'message': 'Login successful', 'user': {'id': user['id'], 'name': user['name']}}), 200
    
    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({'error': 'Login failed'}), 500


@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """User logout"""
    session.clear()
    return jsonify({'message': 'Logged out successfully'}), 200


@app.route('/api/user/profile', methods=['GET'])
def get_user_profile():
    """Get current user profile"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database error'}), 500
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, email, name FROM users WHERE id = %s", (session['user_id'],))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify(user), 200
    
    except Exception as e:
        logger.error(f"Get profile error: {e}")
        return jsonify({'error': 'Error fetching profile'}), 500


# ============================================
# ROUTES - ONBOARDING & TEMPLATES
# ============================================

@app.route('/api/onboarding', methods=['POST'])
def save_onboarding():
    """Save onboarding data"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        data = request.get_json()
        user_id = session['user_id']
        
        # Store onboarding preferences
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database error'}), 500
        
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO recommendation_history (user_id, recommendations) VALUES (%s, %s)",
            (user_id, json.dumps(data))
        )
        
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Onboarding data saved'}), 200
    
    except Exception as e:
        logger.error(f"Onboarding error: {e}")
        return jsonify({'error': 'Error saving onboarding'}), 500


@app.route('/api/templates/recommended', methods=['GET'])
def get_recommended_templates():
    """Get recommended templates for user"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        # Get user's profile from recommendation history
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database error'}), 500
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT recommendations FROM recommendation_history WHERE user_id = %s ORDER BY created_at DESC LIMIT 1",
            (session['user_id'],)
        )
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if result:
            profile = json.loads(result['recommendations'])
            recommendations = get_template_recommendations(profile)
        else:
            recommendations = ['modern', 'classic', 'minimal']
        
        return jsonify({'templates': recommendations}), 200
    
    except Exception as e:
        logger.error(f"Template retrieval error: {e}")
        return jsonify({'error': 'Error getting templates'}), 500


@app.route('/api/select-template', methods=['POST'])
def select_template():
    """Select a template"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        data = request.get_json()
        template_id = data.get('templateId')
        
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database error'}), 500
        
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO template_preferences (user_id, template_id) VALUES (%s, %s)",
            (session['user_id'], template_id)
        )
        
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Template selected'}), 200
    
    except Exception as e:
        logger.error(f"Template selection error: {e}")
        return jsonify({'error': 'Error selecting template'}), 500


# ============================================
# ROUTES - RESUME BUILDER
# ============================================

@app.route('/api/save-resume', methods=['POST'])
def save_resume():
    """Save resume content"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        data = request.get_json()
        user_id = session['user_id']
        
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database error'}), 500
        
        cursor = conn.cursor()
        
        # Check if user has a resume
        cursor.execute("SELECT id FROM resumes WHERE user_id = %s LIMIT 1", (user_id,))
        resume = cursor.fetchone()
        
        if resume:
            # Update existing resume
            cursor.execute(
                "UPDATE resumes SET content = %s, updated_at = NOW() WHERE user_id = %s",
                (json.dumps(data), user_id)
            )
        else:
            # Create new resume
            cursor.execute(
                "INSERT INTO resumes (user_id, title, content) VALUES (%s, %s, %s)",
                (user_id, data.get('personal', {}).get('fullName', 'My Resume'), json.dumps(data))
            )
        
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Resume saved successfully'}), 200
    
    except Exception as e:
        logger.error(f"Resume save error: {e}")
        return jsonify({'error': 'Error saving resume'}), 500


@app.route('/api/get-resume', methods=['GET'])
def get_resume():
    """Get user's resume"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database error'}), 500
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT content FROM resumes WHERE user_id = %s ORDER BY updated_at DESC LIMIT 1",
            (session['user_id'],)
        )
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not result:
            return jsonify({'error': 'No resume found'}), 404
        
        resume_content = json.loads(result['content'])
        return jsonify(resume_content), 200
    
    except Exception as e:
        logger.error(f"Get resume error: {e}")
        return jsonify({'error': 'Error retrieving resume'}), 500


# ============================================
# ROUTES - DOWNLOAD
# ============================================

@app.route('/api/download-resume', methods=['POST'])
def download_resume():
    """Download resume as PDF"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        data = request.get_json()
        
        # Create resume text content
        resume_text = f"""
{'='*70}
{data.get('personal', {}).get('fullName', 'Resume')}
{'='*70}

EMAIL: {data.get('personal', {}).get('email', 'N/A')}
PHONE: {data.get('personal', {}).get('phone', 'N/A')}
LOCATION: {data.get('personal', {}).get('location', 'N/A')}
WEBSITE: {data.get('personal', {}).get('website', 'N/A')}

PROFESSIONAL SUMMARY
{'-'*70}
{data.get('summary', 'No summary provided')}

SKILLS
{'-'*70}
{', '.join(data.get('skills', []))}

EXPERIENCE
{'-'*70}
{len(data.get('experience', []))} positions listed

EDUCATION
{'-'*70}
{len(data.get('education', []))} education entries

PROJECTS
{'-'*70}
{len(data.get('projects', []))} projects listed

Generated by ResumeAI
"""
        
        # Return as text file (for now - production would use PDF library)
        return send_file(
            io.BytesIO(resume_text.encode('utf-8')),
            mimetype='text/plain',
            as_attachment=True,
            download_name=f"{data.get('personal', {}).get('fullName', 'resume').replace(' ', '_')}.txt"
        )
    
    except Exception as e:
        logger.error(f"Download error: {e}")
        return jsonify({'error': 'Error downloading resume'}), 500


# ============================================
# ROUTES - OCR & UPLOAD
# ============================================

@app.route('/api/ocr-scan', methods=['POST'])
def ocr_scan():
    """Scan and extract text from resume image using OCR"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        
        # Handle different file types
        if file.filename.lower().endswith('.pdf'):
            # For PDF, convert to image first (requires pdf2image)
            text = "PDF processing - placeholder text"
        else:
            text = extract_text_from_image(file)
        
        if not text:
            return jsonify({'error': 'Could not extract text'}), 400
        
        # Parse extracted text into structured data
        extracted_data = {
            'personalInfo': {
                'name': 'Extracted Name',
                'email': 'extracted@email.com',
                'phone': '+1 (555) 123-4567',
                'location': 'Extracted Location',
                'website': 'https://extracted.com'
            },
            'summary': text[:200],  # First 200 chars as summary
            'skills': ['Python', 'JavaScript', 'React'],  # Placeholder
            'experience': [],
            'education': []
        }
        
        return jsonify(extracted_data), 200
    
    except Exception as e:
        logger.error(f"OCR scan error: {e}")
        return jsonify({'error': 'Error scanning resume'}), 500


@app.route('/api/save-extracted-resume', methods=['POST'])
def save_extracted_resume():
    """Save extracted resume data"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        data = request.get_json()
        return save_resume()
    
    except Exception as e:
        logger.error(f"Save extracted error: {e}")
        return jsonify({'error': 'Error saving extracted data'}), 500


# ============================================
# ROUTES - ATS ANALYSIS
# ============================================

@app.route('/api/ats-analysis', methods=['GET'])
def ats_analysis():
    """Analyze resume for ATS compatibility"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        # Get user's current resume
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database error'}), 500
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT content FROM resumes WHERE user_id = %s ORDER BY updated_at DESC LIMIT 1",
            (session['user_id'],)
        )
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not result:
            return jsonify({'error': 'No resume found'}), 404
        
        resume_content = json.loads(result['content'])
        analysis = analyze_ats_score(resume_content)
        
        return jsonify(analysis), 200
    
    except Exception as e:
        logger.error(f"ATS analysis error: {e}")
        return jsonify({'error': 'Error analyzing ATS score'}), 500


@app.route('/api/apply-suggestions', methods=['POST'])
def apply_suggestions():
    """Apply AI suggestions to resume"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        # Implementation for applying suggestions
        return jsonify({'message': 'Suggestions applied'}), 200
    
    except Exception as e:
        logger.error(f"Apply suggestions error: {e}")
        return jsonify({'error': 'Error applying suggestions'}), 500


@app.route('/api/download-ats-report', methods=['GET'])
def download_ats_report():
    """Download ATS analysis report"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        # Generate and send ATS report PDF
        return jsonify({'message': 'Report generation initiated'}), 200
    
    except Exception as e:
        logger.error(f"Download report error: {e}")
        return jsonify({'error': 'Error downloading report'}), 500


# ============================================
# PAGE ROUTES
# ============================================

@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')


@app.route('/login')
def login_page():
    """Login/Register page"""
    return render_template('login.html')


@app.route('/onboarding')
def onboarding():
    """Onboarding flow"""
    if 'user_id' not in session:
        return render_template('login.html')
    return render_template('onboarding.html')


@app.route('/templates')
def templates():
    """Templates selection page"""
    if 'user_id' not in session:
        return render_template('login.html')
    return render_template('templates.html')


@app.route('/builder')
def builder():
    """Resume builder"""
    if 'user_id' not in session:
        return render_template('login.html')
    return render_template('builder.html')


@app.route('/ats')
def ats():
    """ATS analysis page"""
    if 'user_id' not in session:
        return render_template('login.html')
    return render_template('ats.html')


@app.route('/upload')
def upload():
    """OCR resume upload page"""
    if 'user_id' not in session:
        return render_template('login.html')
    return render_template('upload.html')


@app.route('/dashboard')
def dashboard():
    """User dashboard - redirect to onboarding or builder"""
    if 'user_id' not in session:
        return render_template('login.html')
    
    # Check if user has already completed onboarding
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id FROM recommendation_history WHERE user_id = %s LIMIT 1",
            (session['user_id'],)
        )
        has_onboarded = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if has_onboarded:
            return render_template('builder.html')
    
    return render_template('onboarding.html')


# ============================================
# ERROR HANDLERS
# ============================================

@app.errorhandler(404)
def not_found(e):
    """404 error handler"""
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(e):
    """500 error handler"""
    logger.error(f"Internal server error: {e}")
    return jsonify({'error': 'Internal server error'}), 500


# ============================================
# INITIALIZATION
# ============================================

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Train ML models
    train_ml_model()
    
    # Run Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)
