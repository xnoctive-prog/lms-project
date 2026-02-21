# run.py
from app import create_app
import os

# Create the Flask application instance
app = create_app()

if __name__ == '__main__':
    # Get port from environment variable (for Render/Heroku) or use default 5000
    port = int(os.environ.get('PORT', 5000))
    
    # Get host from environment variable or use default 0.0.0.0
    host = os.environ.get('HOST', '0.0.0.0')
    
    # Get debug mode from environment variable (default to False in production)
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Print startup information
    print("\n" + "="*60)
    print("🚀 LMS APPLICATION STARTING...")
    print("="*60)
    print(f"📡 Host: {host}")
    print(f"🔌 Port: {port}")
    print(f"🐛 Debug Mode: {debug}")
    print("-"*60)
    
    if debug:
        print("📍 Local URL: http://localhost:5000")
        print("📍 Network URL: http://YOUR_IP_ADDRESS:5000")
        print("👤 Student Login: Enter any username")
        print("👑 Admin Login: admin / admin123")
    else:
        print("✅ Production Mode")
        print("📊 Using production settings")
    
    print("="*60 + "\n")
    
    # Run the app
    app.run(
        host=host,
        port=port,
        debug=debug
    )