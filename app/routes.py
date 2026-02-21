# app/routes.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, VideoProgress, LoginActivity
import os
from datetime import datetime

# Create blueprint
bp = Blueprint('routes', __name__)

@bp.route('/')
def index():
    """Home page - redirect based on login status"""
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for('admin_routes.admin_dashboard'))
        return redirect(url_for('routes.dashboard'))
    return render_template('login.html')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login with username and password"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        password = request.form.get('password', '').strip()
        
        if not name or not password:
            flash('Please enter both username and password', 'danger')
            return redirect(url_for('routes.login'))
        
        # Find user by name
        user = User.query.filter_by(name=name).first()
        
        # Check if user exists and password is correct
        if not user or not user.check_password(password):
            flash('Invalid username or password', 'danger')
            return redirect(url_for('routes.login'))
        
        # Check if user is active
        if not user.is_active:
            flash('Your account has been deactivated. Please contact admin.', 'danger')
            return redirect(url_for('routes.login'))
        
        # Log login activity
        activity = LoginActivity(
            user_id=user.id,
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string[:200] if request.user_agent else None
        )
        db.session.add(activity)
        db.session.commit()
        
        # Log in user
        login_user(user)
        session['is_admin'] = user.is_admin()
        session.permanent = True
        
        flash(f'Welcome back {user.name}!', 'success')
        
        # Redirect based on role
        if user.is_admin():
            return redirect(url_for('admin_routes.admin_dashboard'))
        return redirect(url_for('routes.dashboard'))
    
    return render_template('login.html')

# Signup route is completely removed - no public registration

@bp.route('/dashboard')
@login_required
def dashboard():
    """Student dashboard"""
    # Check if admin trying to access student dashboard
    if current_user.is_admin():
        return redirect(url_for('admin_routes.admin_dashboard'))
    
    # Get all video files
    videos_folder = os.path.join('app', 'static', 'videos')
    video_files = []
    
    if os.path.exists(videos_folder):
        for file in os.listdir(videos_folder):
            if file.endswith(('.mp4', '.webm', '.ogg', '.mov', '.avi')):
                # Check if video is watched
                watched = VideoProgress.query.filter_by(
                    user_id=current_user.id,
                    video_filename=file,
                    completed=True
                ).first() is not None
                
                video_files.append({
                    'filename': file,
                    'title': file.replace('_', ' ').replace('-', ' ').title(),
                    'watched': watched
                })
    
    # Calculate progress
    total_videos = len(video_files)
    watched_videos = current_user.total_videos_watched()
    progress = current_user.completion_percentage(total_videos)
    
    return render_template('dashboard.html',
                         videos=video_files,
                         total_videos=total_videos,
                         watched_videos=watched_videos,
                         progress=progress)

@bp.route('/watch/<path:filename>')
@login_required
def watch_video(filename):
    """Watch video and mark as completed"""
    if current_user.is_admin():
        return redirect(url_for('admin_routes.admin_dashboard'))
    
    # Check if video exists
    videos_folder = os.path.join('app', 'static', 'videos')
    video_path = os.path.join(videos_folder, filename)
    
    if not os.path.exists(video_path):
        flash('Video not found!', 'danger')
        return redirect(url_for('routes.dashboard'))
    
    # Mark as watched
    progress = VideoProgress.query.filter_by(
        user_id=current_user.id,
        video_filename=filename
    ).first()
    
    if not progress:
        progress = VideoProgress(
            user_id=current_user.id,
            video_filename=filename,
            completed=True
        )
        db.session.add(progress)
        db.session.commit()
        flash('Video marked as watched!', 'success')
    elif not progress.completed:
        progress.completed = True
        progress.watched_at = datetime.utcnow()
        db.session.commit()
        flash('Video marked as watched!', 'success')
    
    return render_template('watch.html', filename=filename)

@bp.route('/logout')
@login_required
def logout():
    """Logout user"""
    logout_user()
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('routes.index'))

@bp.route('/profile')
@login_required
def profile():
    """User profile page"""
    return render_template('profile.html', user=current_user)

@bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Change password for logged in user"""
    if request.method == 'POST':
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if not current_user.check_password(current_password):
            flash('Current password is incorrect', 'danger')
            return redirect(url_for('routes.change_password'))
        
        if new_password != confirm_password:
            flash('New passwords do not match', 'danger')
            return redirect(url_for('routes.change_password'))
        
        if len(new_password) < 6:
            flash('Password must be at least 6 characters', 'danger')
            return redirect(url_for('routes.change_password'))
        
        current_user.set_password(new_password)
        db.session.commit()
        flash('Password changed successfully!', 'success')
        return redirect(url_for('routes.profile'))
    
    return render_template('change_password.html')