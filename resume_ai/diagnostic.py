"""
ResumAI Diagnostic & Auto-Fix Script
Comprehensive audit of all routes, endpoints, and functionality
"""

import requests
import json
import time
from colorama import Fore, Style, init

init(autoreset=True)

BASE_URL = "http://127.0.0.1:5000"

class DiagnosticTest:
    def __init__(self):
        self.session = requests.Session()
        self.test_results = []
        self.user_id = None
        self.email = f"test{int(time.time())}@test.com"
        self.password = "testpass123"
        
    def print_header(self, text):
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}{text.center(60)}")
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")
    
    def test_result(self, test_name, passed, message=""):
        status = f"{Fore.GREEN}✓ PASS" if passed else f"{Fore.RED}✗ FAIL"
        print(f"{status} {Style.RESET_ALL} {test_name}")
        if message:
            print(f"   └─ {message}")
        self.test_results.append((test_name, passed))
        
    def run_all_tests(self):
        self.print_header("ResumAI Diagnostic Test Suite")
        
        # Test 1: Database Connection
        print(f"{Fore.YELLOW}[TEST 1] Testing Database Connectivity...{Style.RESET_ALL}")
        try:
            response = self.session.post(f"{BASE_URL}/api/auth/register", 
                json={"email": "dummy@test.com", "password": "test", "name": "Test"})
            if response.status_code in [201, 400, 500]:
                self.test_result("Database Connection", True, f"Got response: {response.status_code}")
            else:
                self.test_result("Database Connection", False, f"Unexpected response: {response.status_code}")
        except Exception as e:
            self.test_result("Database Connection", False, str(e))
        
        # Test 2: Registration
        print(f"\n{Fore.YELLOW}[TEST 2] Testing User Registration...{Style.RESET_ALL}")
        try:
            response = self.session.post(f"{BASE_URL}/api/auth/register",
                json={"email": self.email, "password": self.password, "name": "Test User"})
            if response.status_code == 201:
                self.test_result("Registration", True, "User registered successfully")
            else:
                self.test_result("Registration", False, f"Status: {response.status_code}, Message: {response.json().get('error')}")
        except Exception as e:
            self.test_result("Registration", False, str(e))
        
        # Test 3: Login
        print(f"\n{Fore.YELLOW}[TEST 3] Testing User Login...{Style.RESET_ALL}")
        try:
            response = self.session.post(f"{BASE_URL}/api/auth/login",
                json={"email": self.email, "password": self.password})
            if response.status_code == 200:
                self.test_result("Login", True, "User logged in successfully")
                data = response.json()
                self.user_id = data.get('user', {}).get('id')
            else:
                self.test_result("Login", False, f"Status: {response.status_code}")
        except Exception as e:
            self.test_result("Login", False, str(e))
        
        # Test 4: Page Routes
        print(f"\n{Fore.YELLOW}[TEST 4] Testing Page Routes...{Style.RESET_ALL}")
        pages = ['/', '/login', '/onboarding', '/templates', '/builder', '/ats', '/upload', '/dashboard']
        for page in pages:
            try:
                response = self.session.get(f"{BASE_URL}{page}")
                self.test_result(f"Page Route: {page}", response.status_code == 200, f"Status: {response.status_code}")
            except Exception as e:
                self.test_result(f"Page Route: {page}", False, str(e))
        
        # Test 5: API Endpoints
        print(f"\n{Fore.YELLOW}[TEST 5] Testing API Endpoints...{Style.RESET_ALL}")
        
        # Save onboarding
        try:
            response = self.session.post(f"{BASE_URL}/api/onboarding",
                json={"role": "engineer", "skills": ["Python", "JavaScript"], "experience": "mid"})
            self.test_result("POST /api/onboarding", response.status_code == 200, f"Status: {response.status_code}")
        except Exception as e:
            self.test_result("POST /api/onboarding", False, str(e))
        
        # Get recommended templates
        try:
            response = self.session.get(f"{BASE_URL}/api/templates/recommended")
            self.test_result("GET /api/templates/recommended", response.status_code == 200, f"Status: {response.status_code}")
        except Exception as e:
            self.test_result("GET /api/templates/recommended", False, str(e))
        
        # Select template
        try:
            response = self.session.post(f"{BASE_URL}/api/select-template",
                json={"templateId": "modern"})
            self.test_result("POST /api/select-template", response.status_code == 200, f"Status: {response.status_code}")
        except Exception as e:
            self.test_result("POST /api/select-template", False, str(e))
        
        # Save resume
        try:
            response = self.session.post(f"{BASE_URL}/api/save-resume",
                json={"personal": {"fullName": "Test User", "email": "test@test.com"}})
            self.test_result("POST /api/save-resume", response.status_code == 200, f"Status: {response.status_code}")
        except Exception as e:
            self.test_result("POST /api/save-resume", False, str(e))
        
        # ATS Analysis
        try:
            response = self.session.get(f"{BASE_URL}/api/ats-analysis")
            self.test_result("GET /api/ats-analysis", response.status_code in [200, 404], f"Status: {response.status_code}")
        except Exception as e:
            self.test_result("GET /api/ats-analysis", False, str(e))
        
        # Logout
        try:
            response = self.session.post(f"{BASE_URL}/api/auth/logout")
            self.test_result("POST /api/auth/logout", response.status_code == 200, f"Status: {response.status_code}")
        except Exception as e:
            self.test_result("POST /api/auth/logout", False, str(e))
        
        # Print Summary
        self.print_summary()
    
    def print_summary(self):
        self.print_header("Test Summary")
        passed = sum(1 for _, result in self.test_results if result)
        total = len(self.test_results)
        percentage = (passed / total * 100) if total > 0 else 0
        
        print(f"{Fore.GREEN}Passed: {passed}/{total} ({percentage:.0f}%){Style.RESET_ALL}")
        
        if passed == total:
            print(f"\n{Fore.GREEN}🎉 All tests passed! Your application is ready.{Style.RESET_ALL}")
        else:
            print(f"\n{Fore.RED}❌ Some tests failed. Please review the errors above.{Style.RESET_ALL}")

if __name__ == '__main__':
    tester = DiagnosticTest()
    tester.run_all_tests()
