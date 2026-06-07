"""
Prompts module for scene presets and prompt construction logic.
"""

# Scene Presets with Templates
SCENE_PRESETS = {
    "Nightclub": {
        "template": "A stylish person in a vibrant nightclub setting with neon lights, dancing, energetic atmosphere.",
        "description": "Dynamic nightclub environment"
    },
    "Yacht": {
        "template": "A sophisticated person on a luxury yacht, ocean backdrop, sunny day, relaxed elegance.",
        "description": "Luxury yacht setting"
    },
    "Beach Vacation": {
        "template": "A person enjoying a beautiful beach vacation, sandy shores, clear blue water, tropical paradise.",
        "description": "Tropical beach setting"
    },
    "Luxury Hotel": {
        "template": "A person in an upscale luxury hotel lobby or suite, elegant interior design, sophisticated ambiance.",
        "description": "High-end hotel environment"
    },
    "Rooftop Dinner": {
        "template": "A person at a romantic rooftop dinner setting, city skyline backdrop, evening lights, fine dining.",
        "description": "Rooftop dinner scene"
    },
    "Professional Headshot": {
        "template": "A professional headshot of a person in business attire, clean background, studio lighting, corporate setting.",
        "description": "Professional business headshot"
    },
    "Custom": {
        "template": "",
        "description": "Custom scene (you will provide the full prompt)"
    }
}


def build_final_prompt(preset_name, custom_clothing, custom_mood, custom_lighting, custom_camera, custom_extra):
    """Constructs the final generation prompt from preset and custom details."""
    if preset_name == "Custom":
        # For custom preset, use the extra instructions as the base
        base_prompt = custom_extra if custom_extra.strip() else "A person in a custom scene."
    else:
        base_prompt = SCENE_PRESETS[preset_name]["template"]
    
    # Build custom details string
    custom_parts = []
    if custom_clothing.strip():
        custom_parts.append(f"Wearing {custom_clothing}")
    if custom_mood.strip():
        custom_parts.append(f"Mood: {custom_mood}")
    if custom_lighting.strip():
        custom_parts.append(f"Lighting: {custom_lighting}")
    if custom_camera.strip():
        custom_parts.append(f"Camera style: {custom_camera}")
    
    # Combine base prompt with custom details
    final_prompt = base_prompt
    if custom_parts:
        final_prompt += ". " + ". ".join(custom_parts) + "."
    
    return final_prompt
