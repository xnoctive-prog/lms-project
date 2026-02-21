# app/admin_routes.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, VideoProgress, LoginActivity
from datetime import datetime
import os
from werkzeug.utils import secure_filename
import secrets
import string

# Create blueprint
bp = Blueprint('admin_routes', __name__)

def allowed_file(filename):
    """Check if file extension is allowed"""
    from flask import current_app
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config.get('ALLOWED_EXTENSIONS', {'mp4', 'webm', 'ogg', 'mov', 'avi'})

def format_file_size(size_bytes):
    """Convert bytes to human readable format"""
    if size_bytes == 0:
        return "0 B"
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names)-1:
        size_bytes /= 1024
        i += 1
    return f"{size_bytes:.2f} {size_names[i]}"

@bp.route('/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page - uses hardcoded credentials from config"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        # Check credentials from config
        from flask import current_app
        if (username == current_app.config['ADMIN_USERNAME'] and 
            password == current_app.config['ADMIN_PASSWORD']):
            
            # We'll use the user_loader to load admin
            from flask_login import login_user
            from app import load_user
            
            admin_user = load_user('admin')
            login_user(admin_user)
            session['is_admin'] = True
            session.permanent = True
            flash('Welcome Admin!', 'success')
            return redirect(url_for('admin_routes.admin_dashboard'))
        else:
            flash('Invalid admin credentials', 'danger')
    
    return render_template('admin_login.html')

@bp.route('/dashboard')
@login_required
def admin_dashboard():
    """Admin dashboard"""
    if not session.get('is_admin'):
        flash('Access denied. Admin only.', 'danger')
        return redirect(url_for('routes.dashboard'))
    
    # Get all users (students and admins)
    users = User.query.order_by(User.created_at.desc()).all()
    
    # Count total videos
    videos_folder = os.path.join('app', 'static', 'videos')
    total_videos = 0
    if os.path.exists(videos_folder):
        total_videos = len([f for f in os.listdir(videos_folder) 
                          if f.endswith(('.mp4', '.webm', '.ogg', '.mov', '.avi'))])
    
    # Prepare user data
    user_data = []
    for user in users:
        # Get last login
        last_login = LoginActivity.query.filter_by(user_id=user.id)\
                       .order_by(LoginActivity.login_time.desc()).first()
        
        # Get login count
        login_count = LoginActivity.query.filter_by(user_id=user.id).count()
        
        user_data.append({
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'role': user.role,
            'joined': user.created_at.strftime('%Y-%m-%d %H:%M'),
            'last_login': last_login.login_time.strftime('%Y-%m-%d %H:%M') if last_login else 'Never',
            'videos_watched': user.total_videos_watched(),
            'total_videos': total_videos,
            'progress': user.completion_percentage(total_videos),
            'login_count': login_count,
            'is_active': user.is_active
        })
    
    return render_template('admin_dashboard.html', users=user_data)

@bp.route('/users')
@login_required
def manage_users():
    """Manage all users"""
    if not session.get('is_admin'):
        flash('Access denied. Admin only.', 'danger')
        return redirect(url_for('routes.dashboard'))
    
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin_users.html', users=users)

@bp.route('/users/create', methods=['GET', 'POST'])
@login_required
def create_user():
    """Admin creates a new user"""
    if not session.get('is_admin'):
        flash('Access denied. Admin only.', 'danger')
        return redirect(url_for('routes.dashboard'))
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', f'{name}@lms.local').strip().lower()
        role = request.form.get('role', 'student')
        password_option = request.form.get('password_option')
        
        # Validation
        if not name:
            flash('Username is required', 'danger')
            return render_template('create_user.html')
        
        # Check if username already exists
        if User.query.filter_by(name=name).first():
            flash('Username already exists', 'danger')
            return render_template('create_user.html')
        
        # Check if email already exists (if provided)
        if email and User.query.filter_by(email=email).first():
            flash('Email already exists', 'danger')
            return render_template('create_user.html')
        
        # Handle password
        if password_option == 'auto':
            # Generate random password
            alphabet = string.ascii_letters + string.digits
            password = ''.join(secrets.choice(alphabet) for _ in range(10))
        else:
            password = request.form.get('password', '').strip()
            if len(password) < 6:
                flash('Password must be at least 6 characters', 'danger')
                return render_template('create_user.html')
        
        # Create new user
        new_user = User(
            name=name,
            email=email,
            role=role,
            is_active=True,
            created_by_admin=True
        )
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        # Show password to admin (only once)
        if password_option == 'auto':
            flash(f'User "{name}" created successfully! Generated password: {password}', 'success')
        else:
            flash(f'User "{name}" created successfully!', 'success')
        
        return redirect(url_for('admin_routes.manage_users'))
    
    return render_template('create_user.html')

@bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    """Edit an existing user"""
    if not session.get('is_admin'):
        flash('Access denied. Admin only.', 'danger')
        return redirect(url_for('routes.dashboard'))
    
    user = User.query.get_or_404(user_id)
    
    # Prevent editing the main admin account's critical fields
    is_main_admin = (user.name == 'xnoctive' and user.role == 'admin')
    
    if request.method == 'POST':
        # Allow name change for main admin? Probably not
        if not is_main_admin:
            user.name = request.form.get('name', '').strip()
            user.role = request.form.get('role', 'student')
        
        user.is_active = 'is_active' in request.form
        
        # Update password if provided
        new_password = request.form.get('new_password', '').strip()
        if new_password:
            if len(new_password) < 6:
                flash('Password must be at least 6 characters', 'danger')
                return render_template('edit_user.html', user=user)
            user.set_password(new_password)
        
        db.session.commit()
        flash('User updated successfully!', 'success')
        return redirect(url_for('admin_routes.manage_users'))
    
    return render_template('edit_user.html', user=user, is_main_admin=is_main_admin)

@bp.route('/users/<int:user_id>/toggle-status')
@login_required
def toggle_user_status(user_id):
    """Activate or deactivate a user"""
    if not session.get('is_admin'):
        flash('Access denied. Admin only.', 'danger')
        return redirect(url_for('routes.dashboard'))
    
    user = User.query.get_or_404(user_id)
    
    # Prevent admin from deactivating themselves
    # Check if current user is admin and trying to deactivate themselves
    if hasattr(current_user, 'id') and current_user.id == user.id:
        flash('You cannot deactivate your own account', 'danger')
        return redirect(url_for('admin_routes.manage_users'))
    
    # Also check if trying to deactivate the special admin user (though this shouldn't happen)
    if user.name == 'xnoctive' and user.role == 'admin':
        flash('Cannot deactivate the main admin account', 'danger')
        return redirect(url_for('admin_routes.manage_users'))
    
    user.is_active = not user.is_active
    db.session.commit()
    
    status = 'activated' if user.is_active else 'deactivated'
    flash(f'User "{user.name}" has been {status}.', 'success')
    return redirect(url_for('admin_routes.manage_users'))

@bp.route('/users/<int:user_id>/reset-password', methods=['POST'])
@login_required
def reset_user_password(user_id):
    """Reset a user's password"""
    if not session.get('is_admin'):
        flash('Access denied. Admin only.', 'danger')
        return redirect(url_for('routes.dashboard'))
    
    user = User.query.get_or_404(user_id)
    
    # Generate random password
    alphabet = string.ascii_letters + string.digits
    new_password = ''.join(secrets.choice(alphabet) for _ in range(10))
    
    user.set_password(new_password)
    db.session.commit()
    
    flash(f'Password reset for "{user.name}". New password: {new_password}', 'success')
    return redirect(url_for('admin_routes.manage_users'))

@bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
def delete_user(user_id):
    """Delete a user"""
    if not session.get('is_admin'):
        flash('Access denied. Admin only.', 'danger')
        return redirect(url_for('routes.dashboard'))
    
    user = User.query.get_or_404(user_id)
    
    # Prevent admin from deleting themselves
    if hasattr(current_user, 'id') and current_user.id == user.id:
        flash('You cannot delete your own account', 'danger')
        return redirect(url_for('admin_routes.manage_users'))
    
    # Prevent deleting the main admin account
    if user.name == 'xnoctive' and user.role == 'admin':
        flash('Cannot delete the main admin account', 'danger')
        return redirect(url_for('admin_routes.manage_users'))
    
    name = user.name
    db.session.delete(user)
    db.session.commit()
    
    flash(f'User "{name}" has been deleted.', 'success')
    return redirect(url_for('admin_routes.manage_users'))

@bp.route('/upload-video', methods=['GET', 'POST'])
@login_required
def upload_video():
    """Upload a new video lesson"""
    if not session.get('is_admin'):
        flash('Access denied. Admin only.', 'danger')
        return redirect(url_for('routes.dashboard'))
    
    from flask import current_app
    
    if request.method == 'POST':
        # Check if file was uploaded
        if 'video' not in request.files:
            flash('No file selected', 'danger')
            return redirect(request.url)
        
        file = request.files['video']
        
        if file.filename == '':
            flash('No file selected', 'danger')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            # Secure the filename
            filename = secure_filename(file.filename)
            
            # Add timestamp to avoid duplicates
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
            filename = timestamp + filename
            
            # Save the file
            upload_folder = os.path.join('app', 'static', 'videos')
            os.makedirs(upload_folder, exist_ok=True)
            file.save(os.path.join(upload_folder, filename))
            
            flash(f'Video "{request.form.get("title", filename)}" uploaded successfully!', 'success')
            return redirect(url_for('admin_routes.upload_video'))
        else:
            flash('File type not allowed. Please upload MP4, WebM, OGG, MOV, or AVI files.', 'danger')
    
    # Get list of existing videos
    videos_folder = os.path.join('app', 'static', 'videos')
    videos = []
    
    if os.path.exists(videos_folder):
        for file in os.listdir(videos_folder):
            if file.endswith(('.mp4', '.webm', '.ogg', '.mov', '.avi')):
                file_path = os.path.join(videos_folder, file)
                stat = os.stat(file_path)
                videos.append({
                    'filename': file,
                    'size': format_file_size(stat.st_size),
                    'modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M')
                })
    
    # Sort by modified date (newest first)
    videos.sort(key=lambda x: x['modified'], reverse=True)
    
    return render_template('upload_video.html', videos=videos)

@bp.route('/delete-video/<filename>')
@login_required
def delete_video(filename):
    """Delete a video file"""
    if not session.get('is_admin'):
        flash('Access denied. Admin only.', 'danger')
        return redirect(url_for('routes.dashboard'))
    
    # Security check - prevent directory traversal
    if '..' in filename or '/' in filename or '\\' in filename:
        flash('Invalid filename', 'danger')
        return redirect(url_for('admin_routes.upload_video'))
    
    file_path = os.path.join('app', 'static', 'videos', filename)
    
    if os.path.exists(file_path):
        os.remove(file_path)
        flash(f'Video "{filename}" deleted successfully!', 'success')
    else:
        flash('Video not found', 'danger')
    
    return redirect(url_for('admin_routes.upload_video'))

@bp.route('/logout')
@login_required
def logout():
    """Admin logout"""
    logout_user()
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('routes.index'))