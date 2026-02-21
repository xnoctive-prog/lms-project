# deployment_check.py
"""
Deployment Diagnostic Tool for Flask LMS
Run this before deploying to catch common issues
"""

import os
import sys
import importlib
import traceback
from pathlib import Path

# ANSI colors for output
GREEN = '\033[92m'
YELLOW = '\033[93m'
RED = '\033[91m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_header(text):
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}🔍 {text}{RESET}")
    print(f"{BLUE}{'='*60}{RESET}")

def print_success(text):
    print(f"{GREEN}✅ {text}{RESET}")

def print_warning(text):
    print(f"{YELLOW}⚠️  {text}{RESET}")

def print_error(text):
    print(f"{RED}❌ {text}{RESET}")

def print_info(text):
    print(f"📌 {text}")

def check_file_exists(filepath):
    """Check if a file exists"""
    return os.path.isfile(filepath)

def check_folder_exists(folderpath):
    """Check if a folder exists"""
    return os.path.isdir(folderpath)

def read_file_safe(filepath):
    """Read a file with multiple encoding attempts"""
    encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
    for encoding in encodings:
        try:
            with open(filepath, 'r', encoding=encoding) as f:
                return f.read(), encoding
        except UnicodeDecodeError:
            continue
    return None, None

def check_import(module_name):
    """Check if a module can be imported"""
    try:
        importlib.import_module(module_name)
        return True, None
    except Exception as e:
        return False, str(e)

def main():
    print_header("LMS DEPLOYMENT DIAGNOSTIC TOOL")
    print_info("Checking your application for deployment readiness...\n")
    
    issues_found = 0
    warnings_found = 0
    
    # Step 1: Check Python version
    print_header("STEP 1: Python Environment")
    python_version = sys.version
    print_info(f"Python version: {python_version.split()[0]}")
    if sys.version_info.major == 3 and sys.version_info.minor >= 8:
        print_success("Python version is compatible (3.8+)")
    else:
        print_error("Python version should be 3.8 or higher for Render/PythonAnywhere")
        issues_found += 1
    
    # Step 2: Check virtual environment
    in_venv = sys.prefix != sys.base_prefix
    if in_venv:
        print_success(f"Virtual environment active: {sys.prefix}")
    else:
        print_warning("No virtual environment active. Create one with: python -m venv venv")
        warnings_found += 1
    
    # Step 3: Check requirements.txt
    print_header("STEP 2: Requirements Check")
    if check_file_exists('requirements.txt'):
        print_success("requirements.txt found")
        
        # Read requirements with encoding handling
        content, encoding = read_file_safe('requirements.txt')
        if content:
            requirements = [line.strip() for line in content.split('\n') if line.strip() and not line.startswith('#')]
            print_info(f"Read requirements.txt with {encoding} encoding")
            
            # Check for critical packages
            critical_packages = ['flask', 'flask-sqlalchemy', 'flask-login', 'gunicorn']
            for pkg in critical_packages:
                if any(pkg in req.lower() for req in requirements):
                    print_success(f"✅ {pkg} found in requirements")
                else:
                    if pkg == 'gunicorn':
                        print_warning(f"gunicorn not found in requirements - needed for Render deployment")
                        warnings_found += 1
                    else:
                        print_error(f"{pkg} missing from requirements.txt - CRITICAL")
                        issues_found += 1
        else:
            print_error("Could not read requirements.txt due to encoding issues")
            issues_found += 1
    else:
        print_error("requirements.txt not found!")
        issues_found += 1
    
    # Step 4: Check project structure
    print_header("STEP 3: Project Structure")
    
    # Check app folder
    if check_folder_exists('app'):
        print_success("app/ folder exists")
    else:
        print_error("app/ folder missing!")
        issues_found += 1
    
    # Check templates folder
    if check_folder_exists('app/templates'):
        print_success("app/templates/ folder exists")
    else:
        print_error("app/templates/ folder missing!")
        issues_found += 1
    
    # Check static folder
    if check_folder_exists('app/static'):
        print_success("app/static/ folder exists")
    else:
        print_warning("app/static/ folder missing - needed for CSS/JS")
        warnings_found += 1
    
    # Check run.py with encoding handling
    if check_file_exists('run.py'):
        print_success("run.py found")
        # Check run.py content with safe reading
        content, encoding = read_file_safe('run.py')
        if content:
            print_info(f"Read run.py with {encoding} encoding")
            if 'create_app' in content:
                print_success("run.py contains create_app()")
            else:
                print_warning("run.py may not be properly configured")
        else:
            print_warning("Could not read run.py content due to encoding - but file exists")
    else:
        print_error("run.py not found!")
        issues_found += 1
    
    # Check config.py
    if check_file_exists('config.py'):
        print_success("config.py found")
    else:
        print_error("config.py not found!")
        issues_found += 1
    
    # Step 5: Check critical files in app folder
    print_header("STEP 4: Application Files")
    
    app_files = ['__init__.py', 'models.py', 'routes.py', 'admin_routes.py']
    for file in app_files:
        if check_file_exists(f'app/{file}'):
            print_success(f"app/{file} exists")
        else:
            if file == 'admin_routes.py':
                print_warning(f"app/{file} missing - might be optional")
            else:
                print_error(f"app/{file} missing!")
                issues_found += 1
    
    # Step 6: Check template files
    print_header("STEP 5: Template Files")
    
    required_templates = ['base.html', 'login.html', 'dashboard.html']
    optional_templates = ['admin_login.html', 'admin_dashboard.html', 
                         'manage_students.html', 'profile.html', 
                         'change_password.html', 'upload_video.html']
    
    for template in required_templates:
        if check_file_exists(f'app/templates/{template}'):
            print_success(f"app/templates/{template} exists")
        else:
            print_error(f"app/templates/{template} missing!")
            issues_found += 1
    
    for template in optional_templates:
        if check_file_exists(f'app/templates/{template}'):
            print_success(f"app/templates/{template} exists")
    
    # Step 7: Test importing the app
    print_header("STEP 6: Import Test")
    try:
        # Add current directory to path
        sys.path.insert(0, os.getcwd())
        
        # Try to import create_app
        from app import create_app
        print_success("Successfully imported create_app from app")
        
        # Try to create app instance
        app = create_app()
        print_success("Successfully created Flask app instance")
        
        # Check app configuration
        with app.app_context():
            print_info(f"SECRET_KEY: {'✅ Set' if app.config.get('SECRET_KEY') else '❌ Not set'}")
            print_info(f"SQLALCHEMY_DATABASE_URI: {app.config.get('SQLALCHEMY_DATABASE_URI', 'Not set')}")
            
            # Try to import models
            try:
                from app.models import User
                print_success("Models imported successfully")
            except Exception as e:
                print_error(f"Failed to import models: {e}")
                issues_found += 1
            
    except Exception as e:
        print_error(f"Failed to import/create app: {e}")
        print_error(traceback.format_exc())
        issues_found += 1
    
    # Step 8: Check for Windows-specific issues
    print_header("STEP 7: Deployment Compatibility")
    
    # Check for absolute Windows paths
    python_files = ['run.py', 'config.py', 'app/__init__.py', 'app/models.py', 
                   'app/routes.py', 'app/admin_routes.py']
    
    for py_file in python_files:
        if check_file_exists(py_file):
            content, encoding = read_file_safe(py_file)
            if content:
                if 'C:\\' in content or 'D:\\' in content:
                    print_warning(f"{py_file} contains absolute Windows paths - may fail on Linux")
                    warnings_found += 1
    
    # Step 9: Summary
    print_header("DEPLOYMENT READINESS SUMMARY")
    
    if issues_found == 0 and warnings_found == 0:
        print_success("✅ PERFECT! Your app is ready for deployment!")
        print_info("You can deploy to Render or PythonAnywhere with confidence.")
    elif issues_found == 0:
        print_success(f"✅ Your app has {warnings_found} warnings but should deploy")
        print_info("Review warnings above before deploying")
    else:
        print_error(f"❌ Found {issues_found} critical issues and {warnings_found} warnings")
        print_info("Fix the critical issues before deploying")
    
    print_header("NEXT STEPS")
    if issues_found > 0:
        print_info("1. Fix all ❌ errors above")
        print_info("2. Run this script again")
        print_info("3. Once no errors, proceed to deployment")
    else:
        print_info("1. Push code to GitHub:")
        print_info("   git add .")
        print_info("   git commit -m 'Ready for deployment'")
        print_info("   git push")
        print_info("2. Deploy on Render or PythonAnywhere")
        print_info("3. Set environment variables (SECRET_KEY, ADMIN_USERNAME, ADMIN_PASSWORD)")
    
    return issues_found

if __name__ == '__main__':
    issues = main()
    sys.exit(issues)