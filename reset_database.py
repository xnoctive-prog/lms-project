# reset_database.py
import os
import shutil
import time
from datetime import datetime

print("=" * 60)
print("DATABASE RESET UTILITY")
print("=" * 60)
print("\n⚠️  WARNING: This will DELETE ALL EXISTING DATA!")
print("This includes:")
print("  • All users (students and admins)")
print("  • All video progress records")
print("  • All login activity history")
print("  • All uploaded video metadata")
print("\nPress Ctrl+C within 10 seconds to cancel...")

# Countdown
for i in range(10, 0, -1):
    print(f"\rProceeding in {i} seconds... ", end="", flush=True)
    time.sleep(1)

print("\n\n" + "=" * 60)
print("PROCEEDING WITH DATABASE RESET...")
print("=" * 60)

# Step 1: Check if we're in the right directory
if not os.path.exists('app'):
    print("❌ Error: Cannot find 'app' folder. Are you in the project root directory?")
    exit(1)

# Step 2: Backup existing database if it exists
db_path = os.path.join('instance', 'database.db')
if os.path.exists(db_path):
    # Create backup folder if it doesn't exist
    backup_dir = 'database_backups'
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
    
    # Create backup with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = os.path.join(backup_dir, f'database_backup_{timestamp}.db')
    shutil.copy2(db_path, backup_path)
    print(f"✅ Database backed up to: {backup_path}")
    
    # Delete old database
    os.remove(db_path)
    print("✅ Old database deleted")
else:
    print("ℹ️ No existing database found")

# Step 3: Clear all Python cache files
print("\n🧹 Clearing Python cache files...")
cache_count = 0
for root, dirs, files in os.walk('.'):
    for dir_name in dirs:
        if dir_name == '__pycache__':
            cache_path = os.path.join(root, dir_name)
            shutil.rmtree(cache_path)
            print(f"  Removed: {cache_path}")
            cache_count += 1

if cache_count > 0:
    print(f"✅ Removed {cache_count} cache directories")
else:
    print("ℹ️ No cache directories found")

# Step 4: Create fresh database
print("\n🔄 Creating fresh database...")

try:
    # Import app modules
    from app import create_app, db
    from app.models import User, VideoProgress, LoginActivity
    
    # Create app context
    app = create_app()
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database tables created successfully")
        
        # Create admin user (xnoctive)
        admin = User(
            name='xnoctive',
            email='admin@lms.local',
            role='admin',
            is_active=True,
            created_by_admin=True
        )
        admin.set_password('syedalihassan#123')
        
        db.session.add(admin)
        db.session.commit()
        print("✅ Admin user created:")
        print("   • Username: xnoctive")
        print("   • Password: syedalihassan#123")
        print("   • Email: admin@lms.local")
        
        # Create a sample student (optional)
        sample_student = User(
            name='student1',
            email='student1@lms.local',
            role='student',
            is_active=True,
            created_by_admin=True
        )
        sample_student.set_password('student123')
        
        db.session.add(sample_student)
        db.session.commit()
        print("✅ Sample student created:")
        print("   • Username: student1")
        print("   • Password: student123")
        print("   • Email: student1@lms.local")
        
        # Verify database file
        if os.path.exists(db_path):
            file_size = os.path.getsize(db_path)
            print(f"\n✅ Database file created at: {db_path}")
            print(f"   File size: {file_size:,} bytes")
        else:
            print(f"❌ Error: Database file not found at {db_path}")

except Exception as e:
    print(f"\n❌ Error during database creation: {str(e)}")
    exit(1)

print("\n" + "=" * 60)
print("✅ DATABASE RESET COMPLETE!")
print("=" * 60)
print("\n📊 Database Statistics:")
print(f"  • Users created: 2 (1 admin, 1 student)")
print(f"  • Tables created: 3 (users, video_progress, login_activities)")
print("\n🔑 Login Credentials:")
print("  • Admin: xnoctive / syedalihassan#123")
print("  • Student: student1 / student123")
print("\n▶️  Next steps:")
print("  1. Run your Flask app: python run.py")
print("  2. Login as admin to create more users")
print("  3. Upload videos from admin dashboard")
print("\n" + "=" * 60)