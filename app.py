import streamlit as st
import os
import json
from datetime import datetime
from PIL import Image

# Import modules
from modules.profiles import (
    get_profiles,
    create_profile,
    delete_profile,
    get_profile_reference_images,
    save_reference_images,
)
from modules.prompts import SCENE_PRESETS, build_final_prompt
from modules.storage import (
    load_profile_metadata,
    save_profile_metadata,
    load_generation_jobs,
    save_generation_job,
    save_generation_output,
)
from modules.gallery import get_generations
from modules.comfy_client import (
    check_connection,
    validate_workflow,
    test_full_setup,
    load_config,
    save_config,
    upload_image,
    queue_prompt,
    poll_generation,
    get_generated_image,
)
from modules.storage import load_config as load_config_storage, save_config as save_config_storage

# --- Configuration --- #
PROFILES_DIR = "profiles"
OUTPUTS_DIR = "outputs"
SUPPORTED_FORMATS = {"jpg", "jpeg", "png", "webp", "bmp"}

# Ensure directories exist
os.makedirs(PROFILES_DIR, exist_ok=True)
os.makedirs(OUTPUTS_DIR, exist_ok=True)

# --- Streamlit UI --- #
st.set_page_config(layout="wide", page_title="Identity Scene Generator")
st.title("🎬 Identity Scene Generator v1 (Phase 5)")

# Initialize session state
if "current_profile" not in st.session_state:
    st.session_state.current_profile = None

# Sidebar Navigation
st.sidebar.header("📋 Navigation")
page = st.sidebar.radio("Select a page:", ["Profile Management", "Scene Generation", "Gallery", "Generation Jobs", "System Settings"])

# ============================================================================
# PAGE 1: PROFILE MANAGEMENT
# ============================================================================
if page == "Profile Management":
    st.header("Profile Management")
    
    # Create New Profile Section
    st.subheader("Create a New Profile")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        new_profile_name = st.text_input("Profile Name:", placeholder="e.g., Sarah, John")
    
    with col2:
        create_btn = st.button("Create Profile", type="primary")
    
    if create_btn:
        # Validation
        if not new_profile_name.strip():
            st.error("❌ Profile name cannot be empty.")
        elif new_profile_name in get_profiles(PROFILES_DIR):
            st.error(f"❌ Profile '{new_profile_name}' already exists.")
        else:
            create_profile(new_profile_name, PROFILES_DIR)
            st.session_state.current_profile = new_profile_name
            st.success(f"✅ Profile '{new_profile_name}' created successfully!")
            st.rerun()
    
    st.markdown("---")
    
    # Manage Existing Profiles
    st.subheader("Manage Existing Profiles")
    profiles = get_profiles(PROFILES_DIR)
    
    if not profiles:
        st.info("No profiles yet. Create one above!")
    else:
        # Profile Selection
        selected_profile = st.selectbox(
            "Select a profile:",
            profiles,
            index=0 if st.session_state.current_profile is None else (profiles.index(st.session_state.current_profile) if st.session_state.current_profile in profiles else 0)
        )
        
        st.session_state.current_profile = selected_profile
        
        # Display Profile Info
        metadata = load_profile_metadata(selected_profile, PROFILES_DIR)
        if metadata:
            st.write(f"**Created:** {metadata['created_at']}")
            st.write(f"**Reference Images:** {metadata['reference_count']}")
        
        st.markdown("---")
        
        # Upload Reference Images
        st.subheader(f"Upload Reference Images for '{selected_profile}'")
        st.write("Upload up to 5 reference images (JPG, PNG, WebP, BMP)")
        
        uploaded_files = st.file_uploader(
            "Choose images:",
            type=list(SUPPORTED_FORMATS),
            accept_multiple_files=True,
            key=f"uploader_{selected_profile}"
        )
        
        if uploaded_files:
            if len(uploaded_files) > 5:
                st.warning("⚠️ You can upload a maximum of 5 images. Only the first 5 will be saved.")
                uploaded_files = uploaded_files[:5]
            
            if st.button("Save Images", type="primary"):
                saved_count, errors = save_reference_images(selected_profile, uploaded_files, PROFILES_DIR)
                
                for filename, error in errors:
                    st.error(f"❌ Error saving {filename}: {error}")
                
                # Update metadata
                metadata = load_profile_metadata(selected_profile, PROFILES_DIR)
                metadata["reference_count"] = len(get_profile_reference_images(selected_profile, PROFILES_DIR))
                save_profile_metadata(selected_profile, metadata, PROFILES_DIR)
                
                st.success(f"✅ {saved_count} image(s) saved successfully!")
                st.rerun()
        
        st.markdown("---")
        
        # Display Reference Images
        st.subheader(f"Reference Images for '{selected_profile}'")
        reference_images = get_profile_reference_images(selected_profile, PROFILES_DIR)
        
        if not reference_images:
            st.info("No reference images yet. Upload some above!")
        else:
            # Display thumbnails in a grid
            cols = st.columns(3)
            for idx, img_path in enumerate(reference_images):
                with cols[idx % 3]:
                    img = Image.open(img_path)
                    st.image(img, caption=os.path.basename(img_path), use_column_width=True)
        
        st.markdown("---")
        
        # Delete Profile
        st.subheader("Danger Zone")
        if st.button("🗑️ Delete This Profile", type="secondary"):
            delete_profile(selected_profile, PROFILES_DIR)
            st.session_state.current_profile = None
            st.success(f"✅ Profile '{selected_profile}' deleted.")
            st.rerun()

# ============================================================================
# PAGE 2: SCENE GENERATION
# ============================================================================
elif page == "Scene Generation":
    st.header("Scene Generation")
    
    profiles = get_profiles(PROFILES_DIR)
    
    if not profiles:
        st.warning("⚠️ No profiles available. Please create a profile first in the 'Profile Management' page.")
    else:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Generation Settings")
            
            selected_profile = st.selectbox(
                "Select Profile:",
                profiles,
                key="gen_profile"
            )
            
            st.subheader("Scene Preset")
            selected_preset = st.selectbox(
                "Choose a scene preset:",
                list(SCENE_PRESETS.keys()),
                key="gen_preset"
            )
            
            # Display preset description and template
            preset_info = SCENE_PRESETS[selected_preset]
            st.info(f"**{preset_info['description']}**")
            if preset_info["template"]:
                st.write(f"*Template:* {preset_info['template']}")
            
            st.markdown("---")
            
            st.subheader("Custom Details")
            st.write("Add custom details to enhance the prompt:")
            
            custom_clothing = st.text_input(
                "Clothing:",
                placeholder="e.g., black cocktail dress with silver jewelry",
                key="custom_clothing"
            )
            
            custom_mood = st.text_input(
                "Mood:",
                placeholder="e.g., confident, relaxed, playful",
                key="custom_mood"
            )
            
            custom_lighting = st.text_input(
                "Lighting:",
                placeholder="e.g., warm golden hour, dramatic shadows, studio lights",
                key="custom_lighting"
            )
            
            custom_camera = st.text_input(
                "Camera Style:",
                placeholder="e.g., cinematic, portrait, wide angle, 35mm film",
                key="custom_camera"
            )
            
            custom_extra = st.text_area(
                "Extra Instructions:",
                placeholder="Any additional details or instructions",
                key="custom_extra"
            )
            
            st.markdown("---")
            
            # Build and display final prompt
            final_prompt = build_final_prompt(
                selected_preset,
                custom_clothing,
                custom_mood,
                custom_lighting,
                custom_camera,
                custom_extra
            )
            
            st.subheader("Final Generation Prompt")
            st.text_area(
                "This is the prompt that will be sent to the generator:",
                value=final_prompt,
                disabled=True,
                height=120,
                key="final_prompt_display"
            )
            
            st.markdown("---")
            
            # Action Buttons
            col_btn1, col_btn2 = st.columns(2)
            
            with col_btn1:
                if st.button("🎨 Generate Image", type="primary"):
                    try:
                        config = load_config_storage()
                    except:
                        st.error("❌ Failed to load configuration")
                        st.stop()
                    
                    if not config.get("positive_prompt_node_id"):
                        st.error("❌ Positive Prompt Node ID not configured. Go to System Settings.")
                        st.stop()
                    if not config.get("reference_image_node_id"):
                        st.error("❌ Reference Image Node ID not configured. Go to System Settings.")
                        st.stop()
                    if not config.get("save_image_node_id"):
                        st.error("❌ Save Image Node ID not configured. Go to System Settings.")
                        st.stop()
                    
                    ref_images = get_profile_reference_images(selected_profile, PROFILES_DIR)
                    if not ref_images:
                        st.error("❌ No reference images for this profile. Upload some first.")
                        st.stop()
                    
                    reference_image_path = ref_images[0]
                    
                    try:
                        with open(config["workflow_path"], "r") as f:
                            workflow = json.load(f)
                    except Exception as e:
                        st.error(f"❌ Failed to load workflow: {e}")
                        st.stop()
                    
                    st.info("Uploading reference image...")
                    success, result = upload_image(config["comfy_url"], reference_image_path)
                    if not success:
                        st.error(f"❌ Failed to upload image: {result}")
                        st.stop()
                    ref_image_filename = result
                    
                    try:
                        workflow[config["positive_prompt_node_id"]]["inputs"]["text"] = final_prompt
                        workflow[config["reference_image_node_id"]]["inputs"]["image"] = ref_image_filename
                    except Exception as e:
                        st.error(f"❌ Failed to inject values into workflow: {e}")
                        st.stop()
                    
                    st.info("Queuing generation...")
                    success, prompt_id = queue_prompt(config["comfy_url"], workflow)
                    if not success:
                        st.error(f"❌ Failed to queue prompt: {prompt_id}")
                        st.stop()
                    
                    st.info(f"Generating (Prompt ID: {prompt_id})...")
                    success, poll_msg = poll_generation(config["comfy_url"], prompt_id, max_wait=300)
                    if not success:
                        st.error(f"❌ {poll_msg}")
                        st.stop()
                    
                    st.info("Downloading generated image...")
                    success, image_path = get_generated_image(
                        config["comfy_url"],
                        prompt_id,
                        config["save_image_node_id"],
                        OUTPUTS_DIR
                    )
                    if not success:
                        st.error(f"❌ Failed to retrieve image: {image_path}")
                        st.stop()
                    
                    save_generation_output(
                        image_path,
                        selected_profile,
                        selected_preset,
                        custom_clothing,
                        custom_mood,
                        custom_lighting,
                        custom_camera,
                        custom_extra,
                        final_prompt,
                        OUTPUTS_DIR,
                        prompt_id,
                        reference_image_path
                    )
                    st.success(f"✅ Image generated and saved!")
                    st.rerun()
            
            with col_btn2:
                if st.button("💾 Save Prompt Test", type="secondary"):
                    job = save_generation_job(
                        selected_profile,
                        selected_preset,
                        custom_clothing,
                        custom_mood,
                        custom_lighting,
                        custom_camera,
                        custom_extra,
                        final_prompt
                    )
                    st.success(f"✅ Prompt test saved! (Job ID: {job['id']})")
        
        with col2:
            st.subheader("Profile Preview")
            reference_images = get_profile_reference_images(selected_profile, PROFILES_DIR)
            if reference_images:
                st.image(Image.open(reference_images[0]), caption="First Reference Image", use_column_width=True)
            else:
                st.info("No reference images for this profile.")

# ============================================================================
# PAGE 3: GALLERY
# ============================================================================
elif page == "Gallery":
    st.header("Output Gallery")
    
    generations = get_generations(OUTPUTS_DIR)
    
    if not generations:
        st.info("No generations yet. Go to 'Scene Generation' to create some!")
    else:
        st.write(f"Total generations: {len(generations)}")
        st.markdown("---")
        
        for gen in generations:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                try:
                    st.image(gen["image_path"], use_column_width=True)
                except Exception as e:
                    st.error(f"Error loading image: {e}")
            
            with col2:
                st.write(f"**Profile:** {gen['profile']}")
                st.write(f"**Preset:** {gen['preset']}")
                st.write(f"**Created:** {gen['date_created']}")
                st.write(f"**Prompt:** {gen['final_prompt']}")
            
            st.markdown("---")

# ============================================================================
# PAGE 4: GENERATION JOBS
# ============================================================================
elif page == "Generation Jobs":
    st.header("Generation Jobs Log")
    
    jobs = load_generation_jobs()
    
    if not jobs:
        st.info("No generation jobs saved yet. Go to 'Scene Generation' and click 'Save Prompt Test' to create one!")
    else:
        st.write(f"Total saved jobs: {len(jobs)}")
        st.markdown("---")
        
        for job in reversed(jobs):  # Show newest first
            with st.expander(f"Job #{job['id']} - {job['timestamp']} - {job['profile']} - {job['preset']}"):
                st.write(f"**Timestamp:** {job['timestamp']}")
                st.write(f"**Profile:** {job['profile']}")
                st.write(f"**Preset:** {job['preset']}")
                
                st.subheader("Custom Details")
                custom = job['custom_details']
                st.write(f"- **Clothing:** {custom['clothing'] if custom['clothing'] else 'N/A'}")
                st.write(f"- **Mood:** {custom['mood'] if custom['mood'] else 'N/A'}")
                st.write(f"- **Lighting:** {custom['lighting'] if custom['lighting'] else 'N/A'}")
                st.write(f"- **Camera Style:** {custom['camera_style'] if custom['camera_style'] else 'N/A'}")
                st.write(f"- **Extra Instructions:** {custom['extra_instructions'] if custom['extra_instructions'] else 'N/A'}")
                
                st.subheader("Final Prompt")
                st.text_area(
                    "Prompt:",
                    value=job['final_prompt'],
                    disabled=True,
                    height=100,
                    key=f"job_prompt_{job['id']}"
                )

# ============================================================================
# PAGE 5: SYSTEM SETTINGS
# ============================================================================
elif page == "System Settings":
    st.header("System Settings")
    
    # Load current config
    try:
        config = load_config_storage()
        if config is None:
            config = {
                "comfy_url": "http://127.0.0.1:8188",
                "workflow_path": "workflows/flux_klein_workflow.json",
                "output_folder": "outputs",
                "batch_size": 1
            }
    except Exception as e:
        st.error(f"Error loading config: {e}")
        config = {}
    
    st.subheader("ComfyUI Configuration")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Configuration inputs
        comfy_url = st.text_input(
            "ComfyUI Server URL:",
            value=config.get("comfy_url", "http://127.0.0.1:8188"),
            placeholder="http://127.0.0.1:8188",
            key="comfy_url_input"
        )
        
        workflow_path = st.text_input(
            "Workflow JSON Path:",
            value=config.get("workflow_path", "workflows/flux_klein_workflow.json"),
            placeholder="workflows/flux_klein_workflow.json",
            key="workflow_path_input"
        )
        
        output_folder = st.text_input(
            "Output Folder:",
            value=config.get("output_folder", "outputs"),
            placeholder="outputs",
            key="output_folder_input"
        )
        
        batch_size = st.number_input(
            "Batch Size:",
            value=config.get("batch_size", 1),
            min_value=1,
            max_value=10,
            key="batch_size_input"
        )
        
        st.markdown("---")
        st.subheader("Node Mapping (for ComfyUI workflow)")
        st.write("Enter the node IDs from your ComfyUI workflow:")
        
        positive_prompt_node_id = st.text_input(
            "Positive Prompt Node ID:",
            value=config.get("positive_prompt_node_id", "6"),
            placeholder="e.g., 6",
            key="positive_prompt_node_id_input"
        )
        
        reference_image_node_id = st.text_input(
            "Reference Image (LoadImage) Node ID:",
            value=config.get("reference_image_node_id", "4"),
            placeholder="e.g., 4",
            key="reference_image_node_id_input"
        )
        
        save_image_node_id = st.text_input(
            "Save Image Node ID:",
            value=config.get("save_image_node_id", "8"),
            placeholder="e.g., 8",
            key="save_image_node_id_input"
        )
        
        # Save config button
        if st.button("💾 Save Configuration", type="primary"):
            new_config = {
                "comfy_url": comfy_url,
                "workflow_path": workflow_path,
                "output_folder": output_folder,
                "batch_size": batch_size,
                "positive_prompt_node_id": positive_prompt_node_id,
                "reference_image_node_id": reference_image_node_id,
                "save_image_node_id": save_image_node_id
            }
            try:
                save_config_storage(new_config)
                st.success("✅ Configuration saved successfully!")
            except Exception as e:
                st.error(f"❌ Error saving configuration: {e}")
    
    with col1:
        st.markdown("---")
        st.subheader("Connection Testing")
        
        if st.button("🔌 Test ComfyUI Connection", type="secondary"):
            st.info("Testing connection...")
            is_connected, msg = check_connection(comfy_url)
            if is_connected:
                st.success(msg)
            else:
                st.error(msg)
        
        if st.button("✓ Validate Workflow File", type="secondary"):
            st.info("Validating workflow...")
            is_valid, msg = validate_workflow(workflow_path)
            if is_valid:
                st.success(msg)
            else:
                st.error(msg)
        
        if st.button("🔍 Full System Check", type="secondary"):
            st.info("Running full system check...")
            results = test_full_setup()
            
            st.write(f"**Overall Status:** {results['overall_status']}")
            st.write(f"**ComfyUI URL:** {results.get('comfy_url', 'N/A')}")
            st.write(f"**Workflow Path:** {results.get('workflow_path', 'N/A')}")
            
            st.markdown("---")
            st.write("**Connection Test:**")
            if results['connection_ok']:
                st.success(results['connection_msg'])
            else:
                st.error(results['connection_msg'])
            
            st.write("**Workflow Validation:**")
            if results['workflow_ok']:
                st.success(results['workflow_msg'])
            else:
                st.error(results['workflow_msg'])

# --- Mock Data Setup (Run once) ---
# Create a dummy profile with reference images for demonstration
if not os.path.exists(os.path.join(PROFILES_DIR, "Sarah")):
    create_profile("Sarah", PROFILES_DIR)
    references_dir = os.path.join(PROFILES_DIR, "Sarah", "references")
    try:
        for i in range(3):
            dummy_img = Image.new('RGB', (200, 200), color=(100 + i * 50, 150, 200))
            dummy_img.save(os.path.join(references_dir, f"photo{i+1}.jpg"))
        
        # Update metadata
        metadata = load_profile_metadata("Sarah", PROFILES_DIR)
        metadata["reference_count"] = 3
        save_profile_metadata("Sarah", metadata, PROFILES_DIR)
        print("Created dummy profile 'Sarah' with 3 placeholder reference images.")
    except Exception as e:
        print(f"Error creating dummy profile: {e}")
