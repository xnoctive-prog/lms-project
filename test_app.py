# test_app.py
import os
import sys

print("="*50)
print("Testing Application Setup")
print("="*50)

# Check current directory
print(f"Current directory: {os.getcwd()}")

# Check folder structure
folders = ['app', 'app/templates', 'app/static', 'app/static/css', 
           'app/static/js', 'app/static/videos', 'instance']

for folder in folders:
    if os.path.exists(folder):
        print(f"✓ {folder} exists")
    else:
        print(f"✗ {folder} missing")

# Check Python files
files = ['config.py', 'run.py', 'app/__init__.py', 'app/models.py', 
         'app/routes.py', 'app/admin_routes.py']

for file in files:
    if os.path.exists(file):
        size = os.path.getsize(file)
        print(f"✓ {file} exists ({size} bytes)")
    else:
        print(f"✗ {file} missing")

# Check template files
templates = ['base.html', 'login.html', 'admin_login.html', 'dashboard.html', 
             'watch.html', 'admin_dashboard.html', 'student_detail.html']

for template in templates:
    path = f"app/templates/{template}"
    if os.path.exists(path):
        print(f"✓ Template {template} exists")
    else:
        print(f"✗ Template {template} missing")

print("="*50)
print("Test complete!")
print("="*50)