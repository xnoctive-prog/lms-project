# create_admin.py
from app import create_app, db
from app.models import User
from datetime import datetime

def create_admin_user():
    """Create admin user with specified username and password"""
    app = create_app()
    with app.app_context():
        # Check if admin already exists (using the username 'xnoctive')
        admin = User.query.filter_by(name='xnoctive').first()
        
        if not admin:
            # Create admin user
            admin = User(
                name='xnoctive',
                email='admin@lms.local',  # Dummy email
                role='admin',
                is_active=True,
                created_by_admin=True,
                created_at=datetime.utcnow()
            )
            # Set the password
            admin.set_password('syedalihassan#123')
            
            db.session.add(admin)
            db.session.commit()
            
            print('=' * 60)
            print('✅ ADMIN USER CREATED SUCCESSFULLY!')
            print('=' * 60)
            print('Username: xnoctive')
            print('Password: syedalihassan#123')
            print('Email: admin@lms.local')
            print('Role: admin')
            print('-' * 60)
            print('You can now login to admin panel with these credentials.')
            print('=' * 60)
        else:
            print('=' * 60)
            print('ℹ️ ADMIN USER ALREADY EXISTS')
            print('=' * 60)
            print('Username: xnoctive')
            print('Password: syedalihassan#123')
            print('Email:', admin.email)
            print('Role:', admin.role)
            print('=' * 60)

if __name__ == '__main__':
    create_admin_user()