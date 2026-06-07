"""
Gallery module for displaying generated outputs and generation jobs.
"""

import os
import json
from datetime import datetime


def get_generations(outputs_dir="outputs"):
    """Loads all generated images and their metadata."""
    generations = []
    for filename in os.listdir(outputs_dir):
        if filename.endswith(".json"):
            filepath = os.path.join(outputs_dir, filename)
            try:
                with open(filepath, "r") as f:
                    metadata = json.load(f)
                    generations.append(metadata)
            except Exception as e:
                print(f"Error loading generation metadata: {e}")
    
    # Sort by date created, newest first
    generations.sort(
        key=lambda x: datetime.strptime(
            x.get("date_created", "1970-01-01"), "%Y-%m-%d %H:%M:%S"
        ),
        reverse=True
    )
    return generations
