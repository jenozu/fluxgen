"""
Storage module for handling JSON read/write operations.
Manages profile metadata, generation jobs, and output metadata.
"""

import os
import json
from datetime import datetime

GENERATION_JOBS_FILE = "generation_jobs.json"
CONFIG_FILE = "config.json"


def load_profile_metadata(profile_name, profiles_dir="profiles"):
    """Loads profile metadata from JSON file."""
    metadata_path = os.path.join(profiles_dir, profile_name, "profile.json")
    if os.path.exists(metadata_path):
        with open(metadata_path, "r") as f:
            return json.load(f)
    return None


def save_profile_metadata(profile_name, metadata, profiles_dir="profiles"):
    """Saves profile metadata to JSON file."""
    metadata_path = os.path.join(profiles_dir, profile_name, "profile.json")
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=4)


def load_generation_jobs(jobs_file=GENERATION_JOBS_FILE):
    """Loads all saved generation jobs."""
    if os.path.exists(jobs_file):
        with open(jobs_file, "r") as f:
            return json.load(f)
    return []


def save_generation_job(profile, preset, custom_clothing, custom_mood, custom_lighting, custom_camera, custom_extra, final_prompt, jobs_file=GENERATION_JOBS_FILE):
    """Saves a generation job to the local log."""
    jobs = load_generation_jobs(jobs_file)
    job = {
        "id": len(jobs) + 1,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "profile": profile,
        "preset": preset,
        "custom_details": {
            "clothing": custom_clothing,
            "mood": custom_mood,
            "lighting": custom_lighting,
            "camera_style": custom_camera,
            "extra_instructions": custom_extra
        },
        "final_prompt": final_prompt
    }
    jobs.append(job)
    with open(jobs_file, "w") as f:
        json.dump(jobs, f, indent=4)
    return job


def save_generation_output(image_path, profile, preset, custom_clothing, custom_mood, custom_lighting, custom_camera, custom_extra, final_prompt, outputs_dir="outputs", prompt_id=None, reference_image_path=None):
    """Saves generation output metadata."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    metadata_path = os.path.join(outputs_dir, f"output_{timestamp}.json")
    
    metadata = {
        "image_path": image_path,
        "profile": profile,
        "preset": preset,
        "custom_details": {
            "clothing": custom_clothing,
            "mood": custom_mood,
            "lighting": custom_lighting,
            "camera_style": custom_camera,
            "extra_instructions": custom_extra
        },
        "final_prompt": final_prompt,
        "prompt_id": prompt_id,
        "reference_image_path": reference_image_path,
        "status": "completed",
        "date_created": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=4)
    
    return metadata


def load_config(config_file=CONFIG_FILE):
    """Loads configuration from config.json."""
    if os.path.exists(config_file):
        with open(config_file, "r") as f:
            return json.load(f)
    return None


def save_config(config, config_file=CONFIG_FILE):
    """Saves configuration to config.json."""
    with open(config_file, "w") as f:
        json.dump(config, f, indent=4)
