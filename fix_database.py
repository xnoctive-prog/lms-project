# fix_database.py
import sqlite3
import os
from datetime import datetime

print("="*60)
print("DATABASE FIX UTILITY")
print("="*60)

# Path to your database
db_path = os.path.join('instance', 'database.db')

if not os.path.exists(db_path):
    print(f"❌ Database not found at {db_path}")
    print("Please run the app first to create the database.")
    exit(1)

print(f"✓ Found database at {db_path}")

# Connect to the database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Check current columns in students table
print("\n📊 Checking students table...")
cursor.execute("PRAGMA table_info(students)")
columns = cursor.fetchall()
column_names = [col[1] for col in columns]
print(f"Current columns: {', '.join(column_names)}")

# Add missing columns to students table
columns_added = 0

if 'is_blocked' not in column_names:
    print("➕ Adding is_blocked column...")
    cursor.execute("ALTER TABLE students ADD COLUMN is_blocked BOOLEAN DEFAULT 0")
    columns_added += 1
else:
    print("✓ is_blocked column already exists")

if 'blocked_at' not in column_names:
    print("➕ Adding blocked_at column...")
    cursor.execute("ALTER TABLE students ADD COLUMN blocked_at DATETIME")
    columns_added += 1
else:
    print("✓ blocked_at column already exists")

if 'block_reason' not in column_names:
    print("➕ Adding block_reason column...")
    cursor.execute("ALTER TABLE students ADD COLUMN block_reason VARCHAR(200)")
    columns_added += 1
else:
    print("✓ block_reason column already exists")

# Check login_activities table
print("\n📊 Checking login_activities table...")
cursor.execute("PRAGMA table_info(login_activities)")
columns = cursor.fetchall()
column_names = [col[1] for col in columns]
print(f"Current columns: {', '.join(column_names)}")

if 'ip_address' not in column_names:
    print("➕ Adding ip_address column...")
    cursor.execute("ALTER TABLE login_activities ADD COLUMN ip_address VARCHAR(45)")
    columns_added += 1
else:
    print("✓ ip_address column already exists")

if 'user_agent' not in column_names:
    print("➕ Adding user_agent column...")
    cursor.execute("ALTER TABLE login_activities ADD COLUMN user_agent VARCHAR(200)")
    columns_added += 1
else:
    print("✓ user_agent column already exists")

# Commit changes
conn.commit()

# Verify columns were added
print("\n✅ Verifying changes...")
cursor.execute("PRAGMA table_info(students)")
columns = cursor.fetchall()
print("Students table now has:", [col[1] for col in columns])

cursor.execute("PRAGMA table_info(login_activities)")
columns = cursor.fetchall()
print("Login_activities table now has:", [col[1] for col in columns])

# Close connection
conn.close()

print("\n" + "="*60)
if columns_added > 0:
    print(f"✅ SUCCESS! Added {columns_added} missing columns to your database.")
else:
    print("✅ All columns already exist! Your database is up to date.")
print("="*60)

print("\nYou can now run your Flask app normally:")
print("python run.py")