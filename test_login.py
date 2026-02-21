# test_login.py
from flask import Flask
from flask_login import LoginManager, UserMixin, login_user, login_required, current_user
import os

# Create minimal app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'test-key'

# Setup login manager
login_manager = LoginManager()
login_manager.init_app(app)

# Simple user class
class User(UserMixin):
    def __init__(self, id):
        self.id = id

# User loader
@login_manager.user_loader
def load_user(user_id):
    return User(user_id)

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return f"Logged in as {current_user.id}"
    return "Not logged in"

@app.route('/login/<user_id>')
def login(user_id):
    user = User(user_id)
    login_user(user)
    return f"Logged in as {user_id}"

if __name__ == '__main__':
    app.run(debug=True, port=5002)