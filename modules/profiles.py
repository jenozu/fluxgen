"""
Profiles module for identity profile management.
Handles profile creation, loading, deletion, and reference image operations.
"""

import os
import shutil
from datetime import datetime
from PIL import Image
from modules.storage import save_profile_metadata

SUPPORTED_FORMATS = {"jpg", "jpeg", "png", "webp", "bmp"}


def get_profiles(profiles_dir="profiles"):
    """Returns a list of available identity profiles."""
    profiles = []
    for d in os.listdir(profiles_dir):
        profile_path = os.path.join(profiles_dir, d)
        if os.path.isdir(profile_path):
            profiles.append(d)
    return sorted(profiles)


def create_profile(profile_name, profiles_dir="profiles"):
    """Creates a new profile directory structure."""
    profile_path = os.path.join(profiles_dir, profile_name)
    references_path = os.path.join(profile_path, "references")
    
    os.makedirs(references_path, exist_ok=True)
    
    metadata = {
        "name": profile_name,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "reference_count": 0
    }
    save_profile_metadata(profile_name, metadata, profiles_dir)


def delete_profile(profile_name, profiles_dir="profiles"):
    """Deletes a profile and all its contents."""
    profile_path = os.path.join(profiles_dir, profile_name)
    if os.path.exists(profile_path):
        shutil.rmtree(profile_path)


def get_profile_reference_images(profile_name, profiles_dir="profiles"):
    """Returns a list of reference images for a profile."""
    references_dir = os.path.join(profiles_dir, profile_name, "references")
    if not os.path.exists(references_dir):
        return []
    
    images = []
    for filename in os.listdir(references_dir):
        if filename.lower().split(".")[-1] in SUPPORTED_FORMATS:
            images.append(os.path.join(references_dir, filename))
    return sorted(images)


def save_reference_images(profile_name, uploaded_files, profiles_dir="profiles"):
    """Saves uploaded reference images to a profile's references folder."""
    references_dir = os.path.join(profiles_dir, profile_name, "references")
    os.makedirs(references_dir, exist_ok=True)
    
    saved_count = 0
    errors = []
    
    for uploaded_file in uploaded_files:
        try:
            # Validate image
            img = Image.open(uploaded_file)
            img.verify()
            
            # Save image
            file_path = os.path.join(references_dir, uploaded_file.name)
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            saved_count += 1
        except Exception as e:
            errors.append((uploaded_file.name, str(e)))
    
    return saved_count, errors
