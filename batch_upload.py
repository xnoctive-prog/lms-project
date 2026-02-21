# batch_upload.py
import os
import shutil
from datetime import datetime

def batch_upload_videos(source_folder):
    """Batch upload all videos from a source folder"""
    
    # Destination folder
    dest_folder = os.path.join('app', 'static', 'videos')
    
    # Create destination if it doesn't exist
    os.makedirs(dest_folder, exist_ok=True)
    
    # Supported video formats
    video_extensions = ('.mp4', '.webm', '.ogg', '.mov', '.avi', '.mkv')
    
    # Counter for uploaded files
    uploaded = 0
    skipped = 0
    
    print(f"Scanning {source_folder} for videos...")
    
    for filename in os.listdir(source_folder):
        if filename.lower().endswith(video_extensions):
            source_path = os.path.join(source_folder, filename)
            dest_path = os.path.join(dest_folder, filename)
            
            # Check if file already exists
            if os.path.exists(dest_path):
                # Add timestamp to avoid overwriting
                name, ext = os.path.splitext(filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                new_filename = f"{name}_{timestamp}{ext}"
                dest_path = os.path.join(dest_folder, new_filename)
                print(f"⚠️  {filename} exists, saving as {new_filename}")
            
            # Copy the file
            shutil.copy2(source_path, dest_path)
            print(f"✅ Uploaded: {filename}")
            uploaded += 1
    
    print(f"\nComplete! {uploaded} videos uploaded, {skipped} skipped.")

if __name__ == '__main__':
    # Ask for source folder
    source = input("Enter the path to your videos folder: ").strip()
    
    if os.path.exists(source):
        batch_upload_videos(source)
    else:
        print("❌ Folder not found!")