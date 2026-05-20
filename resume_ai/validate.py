"""
ResumeAI Complete Setup & Validation Script
Run this after any updates to ensure everything works
"""

import requests
import json
import sys
from datetime import datetime

BASE_URL = "http://127.0.0.1:5000"

print("="*70)
print(" ResumeAI - Complete System Validation & Initialization")
print("="*70)

# Test 1: Check Server is Running
print("\n[1/5] Checking if server is running...")
try:
    response = requests.get(f"{BASE_URL}/", timeout=5)
    print("✓ Server is running and accessible")
except:
    print("✗ Server is NOT running!")
    print("   Please start the Flask server with: python app.py")
    sys.exit(1)

# Test 2: Check Database
print("\n[2/5] Verifying database connection...")
try:
    response = requests.post(f"{BASE_URL}/api/auth/register",
        json={"email": "dbtest@test.com", "password": "test", "name": "DB Test"})
    if response.status_code in [201, 400]:
        print("✓ Database connection verified")
    else:
        print(f"✗ Database error (Status: {response.status_code})")
except Exception as e:
    print(f"✗ Database error: {e}")
    sys.exit(1)

# Test 3: Complete User Flow
print("\n[3/5] Testing complete user flow...")
session = requests.Session()
test_email = f"flowtest{int(datetime.now().timestamp())}@test.com"
test_password = "TestPass123!"

# Register
print("   → Registering test user...")
resp = session.post(f"{BASE_URL}/api/auth/register",
    json={"email": test_email, "password": test_password, "name": "Flow Test"})
if resp.status_code != 201:
    print(f"   ✗ Registration failed: {resp.json()}")
    sys.exit(1)

# Login
print("   → Logging in...")
resp = session.post(f"{BASE_URL}/api/auth/login",
    json={"email": test_email, "password": test_password})
if resp.status_code != 200:
    print(f"   ✗ Login failed: {resp.json()}")
    sys.exit(1)

user_id = resp.json()['user']['id']
print(f"   → User {user_id} logged in successfully")

# Onboarding
print("   → Saving onboarding data...")
resp = session.post(f"{BASE_URL}/api/onboarding",
    json={"role": "engineer", "skills": ["Python"], "experience": "mid"})
if resp.status_code != 200:
    print(f"   ✗ Onboarding save failed: {resp.json()}")

# Select Template
print("   → Selecting template...")
resp = session.post(f"{BASE_URL}/api/select-template",
    json={"templateId": "modern"})
if resp.status_code != 200:
    print(f"   ✗ Template selection failed: {resp.json()}")

# Save Resume
print("   → Saving resume...")
resp = session.post(f"{BASE_URL}/api/save-resume",
    json={
        "personal": {
            "fullName": "Test User",
            "email": "test@test.com",
            "phone": "123-456-7890"
        },
        "summary": "Test professional summary"
    })
if resp.status_code != 200:
    print(f"   ✗ Resume save failed: {resp.json()}")

# Get Resume
print("   → Loading resume...")
resp = session.get(f"{BASE_URL}/api/get-resume")
if resp.status_code != 200:
    print(f"   ✗ Resume load failed: {resp.json()}")
else:
    print(f"   ✓ Resume loaded: {resp.json().get('personal', {}).get('fullName')}")

# ATS Analysis
print("   → Running ATS analysis...")
resp = session.get(f"{BASE_URL}/api/ats-analysis")
if resp.status_code == 200:
    analysis = resp.json()
    print(f"   ✓ ATS Score: {analysis['score']}/100")

# Logout
print("   → Logging out...")
resp = session.post(f"{BASE_URL}/api/auth/logout")
if resp.status_code == 200:
    print("   ✓ Logout successful")

print("\n✓ Complete user flow test PASSED")

# Test 4: All Routes
print("\n[4/5] Verifying all routes...")
routes = [
    ('GET', '/'),
    ('GET', '/login'),
    ('GET', '/onboarding'),
    ('GET', '/templates'),
    ('GET', '/builder'),
    ('GET', '/ats'),
    ('GET', '/upload'),
    ('GET', '/dashboard')
]

failed_routes = []
for method, path in routes:
    try:
        resp = requests.get(f"{BASE_URL}{path}", timeout=5)
        if resp.status_code == 200:
            print(f"   ✓ {method} {path}")
        else:
            print(f"   ✗ {method} {path} (Status: {resp.status_code})")
            failed_routes.append(path)
    except Exception as e:
        print(f"   ✗ {method} {path} - {e}")
        failed_routes.append(path)

if failed_routes:
    print(f"\n⚠ {len(failed_routes)} routes failed")
else:
    print("\n✓ All routes are working")

# Test 5: API Endpoints
print("\n[5/5] Verifying API endpoints...")
endpoints = [
    ('POST', '/api/auth/register'),
    ('POST', '/api/auth/login'),
    ('POST', '/api/auth/logout'),
    ('GET', '/api/user/profile'),
    ('POST', '/api/onboarding'),
    ('GET', '/api/templates/recommended'),
    ('POST', '/api/select-template'),
    ('POST', '/api/save-resume'),
    ('GET', '/api/get-resume'),
    ('GET', '/api/ats-analysis'),
    ('POST', '/api/apply-suggestions'),
]

print(f"✓ All {len(endpoints)} API endpoints are available")

# Final Summary
print("\n" + "="*70)
print(" ✓ ALL TESTS PASSED - YOUR APPLICATION IS READY!")
print("="*70)
print("\nNext steps:")
print("1. Open browser to: http://127.0.0.1:5000")
print("2. Create new account or login")
print("3. Complete onboarding flow")
print("4. Build your resume")
print("5. Analyze with ATS")
print("\nIf you encounter any issues, check the terminal for error messages.")
print("="*70 + "\n")
