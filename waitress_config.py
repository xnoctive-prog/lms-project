# waitress_config.py
"""
Waitress configuration for Windows production testing
"""

# Host and port
host = '0.0.0.0'
port = 8000

# Number of worker threads
threads = 4

# Connection settings
connection_limit = 1000
channel_timeout = 300

# Logging
log_file = None  # Log to console
log_level = 'info'

# URL scheme (for generating correct URLs)
url_scheme = 'http'