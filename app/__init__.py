# app/__init__.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import os

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    # Create Flask app instance
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object('config.Config')
    
    # Ensure instance folder exists
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass
    
    # Initialize extensions with the app
    db.init_app(app)
    login_manager.init_app(app)
    
    # Configure login
    login_manager.login_view = 'routes.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    # Register blueprints
    from app.routes import bp as routes_bp
    from app.admin_routes import bp as admin_bp
    
    app.register_blueprint(routes_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # Create database tables
    with app.app_context():
        db.create_all()
        print("✓ Database created successfully!")
    
    return app

@login_manager.user_loader
def load_user(user_id):
    """Load user from session"""
    from app.models import User
    
    # Handle admin user (special case)
    if user_id == 'admin':
        class AdminUser:
            def __init__(self):
                self.id = 'admin'
                self.name = 'Admin'
                self.role = 'admin'
                self.is_active = True
            
            def is_authenticated(self):
                return True
            
            def is_active(self):
                return True
            
            def is_anonymous(self):
                return False
            
            def get_id(self):
                return 'admin'
            
            def is_admin(self):
                return True
            
            def __repr__(self):
                return '<AdminUser>'
        
        return AdminUser()
    
    # Handle regular users
    try:
        return User.query.get(int(user_id))
    except:
        return None