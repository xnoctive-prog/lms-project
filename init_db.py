# init_db.py
import os
import sys

print("="*50)
print("Database Initialization Script")
print("="*50)

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

try:
    from app import create_app, db
    from app.models import Student, VideoProgress, LoginActivity
    print("✓ Successfully imported app modules")
except Exception as e:
    print(f"✗ Error importing modules: {e}")
    sys.exit(1)

try:
    app = create_app()
    print("✓ Successfully created Flask app")
except Exception as e:
    print(f"✗ Error creating app: {e}")
    sys.exit(1)

with app.app_context():
    try:
        # Drop all tables (clean slate)
        db.drop_all()
        print("✓ Dropped existing tables")
        
        # Create all tables
        db.create_all()
        print("✓ Created all database tables")
        
        # Verify database file
        db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
        if os.path.exists(db_path):
            print(f"✓ Database created at: {db_path}")
            print(f"  File size: {os.path.getsize(db_path)} bytes")
        else:
            print(f"✗ Database file not found!")
            
    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(1)

print("="*50)
print("Database initialization complete!")
print("="*50)