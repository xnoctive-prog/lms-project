# run_production.py
from app import create_app
import os
import sys

print("="*60)
print("🚀 Starting LMS Production Server...")
print("="*60)

# Try to import waitress
try:
    from waitress import serve
    print("✅ Waitress imported successfully")
except ImportError as e:
    print(f"❌ Failed to import waitress: {e}")
    print("\n📦 Installing waitress...")
    os.system(f"{sys.executable} -m pip install waitress")
    print("\n✅ Please run this script again after installation")
    sys.exit(1)

# Create app
try:
    app = create_app()
    print("✅ Flask app created successfully")
except Exception as e:
    print(f"❌ Failed to create app: {e}")
    sys.exit(1)

if __name__ == '__main__':
    # Get configuration from environment
    port = int(os.environ.get('PORT', 8000))
    host = os.environ.get('HOST', '0.0.0.0')
    
    # Get local IP for network access
    try:
        import socket
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
    except:
        local_ip = "YOUR_IP_ADDRESS"
    
    print("\n" + "="*60)
    print("🚀 SERVER CONFIGURATION")
    print("="*60)
    print(f"📡 Host: {host}")
    print(f"🔌 Port: {port}")
    print(f"🔄 Server: Waitress")
    print(f"🧵 Threads: 4")
    print("-"*60)
    print(f"📍 Local URL: http://localhost:{port}")
    print(f"📍 Network URL: http://{local_ip}:{port}")
    print("="*60 + "\n")
    
    # Serve with Waitress
    try:
        serve(
            app,
            host=host,
            port=port,
            threads=4,
            url_scheme='http',
            connection_limit=1000,
            channel_timeout=300
        )
    except Exception as e:
        print(f"❌ Server error: {e}")
        sys.exit(1)