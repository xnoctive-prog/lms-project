# config.py
import os

class Config:
    # Security
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-please-change-in-production'
    
    # Database
    basedir = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, 'instance', 'database.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Admin credentials (using your specified username and password)
    ADMIN_USERNAME = 'xnoctive'
    ADMIN_PASSWORD = 'syedalihassan#123'
    
    # Videos path
    VIDEOS_FOLDER = os.path.join('app', 'static', 'videos')
    
    # Upload settings
    UPLOAD_FOLDER = os.path.join('app', 'static', 'videos')
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB max file size
    ALLOWED_EXTENSIONS = {'mp4', 'webm', 'ogg', 'mov', 'avi'}