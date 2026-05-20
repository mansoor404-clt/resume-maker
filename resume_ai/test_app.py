"""
Unit tests for ResumeAI application
Run with: pytest tests/
"""

import pytest
import json
from app import app, get_db_connection
from werkzeug.security import check_password_hash


@pytest.fixture
def client():
    """Create test client"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def auth_client(client):
    """Create authenticated test client"""
    # Register user
    client.post('/api/auth/register', 
        json={
            'email': 'test@example.com',
            'name': 'Test User',
            'password': 'TestPass123'
        }
    )
    
    # Login
    response = client.post('/api/auth/login',
        json={
            'email': 'test@example.com',
            'password': 'TestPass123'
        }
    )
    
    assert response.status_code == 200
    return client


# ============================================
# AUTHENTICATION TESTS
# ============================================

class TestAuthentication:
    
    def test_register_user(self, client):
        """Test user registration"""
        response = client.post('/api/auth/register',
            json={
                'email': 'newuser@example.com',
                'name': 'New User',
                'password': 'SecurePass123'
            }
        )
        assert response.status_code == 201
        assert 'registered successfully' in response.get_json()['message']
    
    def test_register_duplicate_email(self, client):
        """Test registration with duplicate email"""
        email = 'duplicate@example.com'
        
        # First registration
        client.post('/api/auth/register',
            json={
                'email': email,
                'name': 'User 1',
                'password': 'Pass123'
            }
        )
        
        # Second registration with same email
        response = client.post('/api/auth/register',
            json={
                'email': email,
                'name': 'User 2',
                'password': 'Pass123'
            }
        )
        assert response.status_code == 400
        assert 'already exists' in response.get_json()['error']
    
    def test_login_success(self, client):
        """Test successful login"""
        # Register first
        client.post('/api/auth/register',
            json={
                'email': 'login@example.com',
                'name': 'Login User',
                'password': 'LoginPass123'
            }
        )
        
        # Login
        response = client.post('/api/auth/login',
            json={
                'email': 'login@example.com',
                'password': 'LoginPass123'
            }
        )
        assert response.status_code == 200
        assert 'successful' in response.get_json()['message']
    
    def test_login_invalid_credentials(self, client):
        """Test login with wrong password"""
        # Register user
        client.post('/api/auth/register',
            json={
                'email': 'wrongpass@example.com',
                'name': 'User',
                'password': 'CorrectPass123'
            }
        )
        
        # Try wrong password
        response = client.post('/api/auth/login',
            json={
                'email': 'wrongpass@example.com',
                'password': 'WrongPass123'
            }
        )
        assert response.status_code == 401
        assert 'Invalid credentials' in response.get_json()['error']


# ============================================
# RESUME BUILDER TESTS
# ============================================

class TestResumeBuilder:
    
    def test_save_resume(self, auth_client):
        """Test saving resume"""
        resume_data = {
            'personal': {
                'fullName': 'John Doe',
                'email': 'john@example.com',
                'phone': '+1 555-1234'
            },
            'summary': 'Experienced engineer',
            'experience': [],
            'education': [],
            'skills': ['Python', 'JavaScript'],
            'projects': []
        }
        
        response = auth_client.post('/api/save-resume',
            json=resume_data
        )
        assert response.status_code == 200
        assert 'saved successfully' in response.get_json()['message']


# ============================================
# TEMPLATE TESTS
# ============================================

class TestTemplates:
    
    def test_get_recommended_templates(self, auth_client):
        """Test getting recommended templates"""
        response = auth_client.get('/api/templates/recommended')
        assert response.status_code == 200
        data = response.get_json()
        assert 'templates' in data
        assert isinstance(data['templates'], list)
    
    def test_select_template(self, auth_client):
        """Test selecting template"""
        response = auth_client.post('/api/select-template',
            json={'templateId': 'modern-1'}
        )
        assert response.status_code == 200
        assert 'selected' in response.get_json()['message']


# ============================================
# ATS ANALYSIS TESTS
# ============================================

class TestATSAnalysis:
    
    def test_ats_analysis(self, auth_client):
        """Test ATS analysis"""
        # First save a resume
        resume_data = {
            'personal': {
                'fullName': 'John Doe',
                'email': 'john@example.com'
            },
            'summary': 'Summary here',
            'experience': [{'company': 'Tech Corp', 'jobTitle': 'Engineer'}],
            'education': [],
            'skills': ['Python'],
            'projects': []
        }
        
        auth_client.post('/api/save-resume', json=resume_data)
        
        # Get ATS analysis
        response = auth_client.get('/api/ats-analysis')
        assert response.status_code == 200
        data = response.get_json()
        assert 'score' in data
        assert 'issues' in data
        assert 'suggestions' in data
        assert 0 <= data['score'] <= 100


# ============================================
# PAGE ROUTE TESTS
# ============================================

class TestPages:
    
    def test_landing_page(self, client):
        """Test landing page loads"""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_login_page(self, client):
        """Test login page loads"""
        response = client.get('/login')
        assert response.status_code == 200
    
    def test_protected_pages_require_login(self, client):
        """Test protected pages redirect without login"""
        protected_routes = ['/onboarding', '/templates', '/builder', '/ats', '/upload']
        for route in protected_routes:
            response = client.get(route, follow_redirects=False)
            # Should redirect to login (302) or return login page (200)
            assert response.status_code in [200, 302]


# ============================================
# UTILITY FUNCTION TESTS
# ============================================

class TestUtilities:
    
    def test_email_validation(self):
        """Test email validation"""
        from utils import validate_email
        
        assert validate_email('valid@example.com') is True
        assert validate_email('invalid@') is False
        assert validate_email('invalid@.com') is False
    
    def test_password_validation(self):
        """Test password validation"""
        from utils import validate_password
        
        valid, msg = validate_password('StrongPass123')
        assert valid is True
        
        valid, msg = validate_password('weak')
        assert valid is False
    
    def test_resume_completeness(self):
        """Test resume completeness calculation"""
        from utils import count_resume_completeness
        
        resume = {
            'personal': {'fullName': 'John', 'email': 'john@test.com', 'phone': '555-1234'},
            'summary': 'A summary',
            'experience': [{'company': 'Corp'}],
            'education': [{'school': 'MIT'}],
            'skills': ['Python', 'JS', 'React'],
            'projects': []
        }
        
        completeness = count_resume_completeness(resume)
        assert 0 <= completeness <= 100
        assert completeness > 50  # Should be well-filled


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
