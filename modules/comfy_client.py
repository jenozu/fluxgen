"""
ComfyUI client module for connection testing, workflow validation, and generation.
Handles communication with the ComfyUI API server.
"""

import os
import json
import requests
import time
from typing import Tuple, Dict, Any, Optional


def load_config(config_path: str = "config.json") -> Dict[str, Any]:
    """Loads configuration from config.json."""
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")
    
    with open(config_path, "r") as f:
        return json.load(f)


def save_config(config: Dict[str, Any], config_path: str = "config.json") -> None:
    """Saves configuration to config.json."""
    with open(config_path, "w") as f:
        json.dump(config, f, indent=4)


def check_connection(comfy_url: str) -> Tuple[bool, str]:
    """
    Tests whether ComfyUI is running and reachable.
    
    Args:
        comfy_url: The base URL of the ComfyUI server (e.g., http://127.0.0.1:8188)
    
    Returns:
        Tuple of (is_connected: bool, message: str)
    """
    try:
        response = requests.get(f"{comfy_url}/api/", timeout=5)
        if response.status_code == 200:
            return True, "✅ ComfyUI is running and reachable."
        else:
            return False, f"❌ ComfyUI returned status code {response.status_code}. Server may not be ready."
    except requests.exceptions.ConnectionError:
        return False, f"❌ Cannot connect to ComfyUI at {comfy_url}. Is the server running?"
    except requests.exceptions.Timeout:
        return False, f"❌ Connection to ComfyUI timed out. Server may be unresponsive."
    except Exception as e:
        return False, f"❌ Error testing ComfyUI connection: {str(e)}"


def validate_workflow(workflow_path: str) -> Tuple[bool, str]:
    """
    Validates that the workflow JSON file exists and is valid JSON.
    
    Args:
        workflow_path: Path to the workflow JSON file
    
    Returns:
        Tuple of (is_valid: bool, message: str)
    """
    if not workflow_path:
        return False, "❌ Workflow path is empty."
    
    if not os.path.exists(workflow_path):
        return False, f"❌ Workflow file not found at: {workflow_path}"
    
    try:
        with open(workflow_path, "r") as f:
            workflow = json.load(f)
        
        if not isinstance(workflow, dict):
            return False, "❌ Workflow file is not a valid JSON object."
        
        return True, f"✅ Workflow file is valid. ({len(workflow)} nodes found)"
    except json.JSONDecodeError as e:
        return False, f"❌ Workflow file is not valid JSON: {str(e)}"
    except Exception as e:
        return False, f"❌ Error reading workflow file: {str(e)}"


def get_system_info(comfy_url: str) -> Tuple[bool, Dict[str, Any]]:
    """
    Retrieves system information from ComfyUI if available.
    
    Args:
        comfy_url: The base URL of the ComfyUI server
    
    Returns:
        Tuple of (success: bool, info: dict)
    """
    try:
        response = requests.get(f"{comfy_url}/system", timeout=5)
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, {"error": f"Status code {response.status_code}"}
    except Exception as e:
        return False, {"error": str(e)}


def test_full_setup(config_path: str = "config.json") -> Dict[str, Any]:
    """
    Performs a full system check: connection + workflow validation.
    
    Args:
        config_path: Path to the config.json file
    
    Returns:
        Dictionary with results of all checks
    """
    try:
        config = load_config(config_path)
    except Exception as e:
        return {
            "config_loaded": False,
            "config_error": str(e),
            "connection_ok": False,
            "workflow_ok": False,
            "overall_status": "❌ Failed to load configuration"
        }
    
    connection_ok, connection_msg = check_connection(config["comfy_url"])
    workflow_ok, workflow_msg = validate_workflow(config["workflow_path"])
    
    overall_status = "✅ All systems ready!" if (connection_ok and workflow_ok) else "⚠️ Some checks failed"
    
    return {
        "config_loaded": True,
        "comfy_url": config["comfy_url"],
        "workflow_path": config["workflow_path"],
        "connection_ok": connection_ok,
        "connection_msg": connection_msg,
        "workflow_ok": workflow_ok,
        "workflow_msg": workflow_msg,
        "overall_status": overall_status
    }


def upload_image(comfy_url: str, image_path: str) -> Tuple[bool, str]:
    """
    Uploads an image to ComfyUI's upload endpoint.
    
    Args:
        comfy_url: The base URL of the ComfyUI server
        image_path: Path to the image file to upload
    
    Returns:
        Tuple of (success: bool, filename_or_error: str)
    """
    if not os.path.exists(image_path):
        return False, f"Image file not found: {image_path}"
    
    try:
        with open(image_path, "rb") as f:
            files = {"image": f}
            response = requests.post(f"{comfy_url}/upload/image", files=files, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            filename = result.get("name", "")
            return True, filename
        else:
            return False, f"Upload failed with status {response.status_code}"
    except Exception as e:
        return False, f"Error uploading image: {str(e)}"


def queue_prompt(comfy_url: str, workflow: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Submits a workflow to ComfyUI's queue.
    
    Args:
        comfy_url: The base URL of the ComfyUI server
        workflow: The modified workflow dictionary
    
    Returns:
        Tuple of (success: bool, prompt_id_or_error: str)
    """
    try:
        payload = {"prompt": workflow}
        response = requests.post(f"{comfy_url}/prompt", json=payload, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            prompt_id = result.get("prompt_id", "")
            return True, prompt_id
        else:
            return False, f"Queue failed with status {response.status_code}"
    except Exception as e:
        return False, f"Error queuing prompt: {str(e)}"


def get_history(comfy_url: str, prompt_id: str) -> Tuple[bool, Dict[str, Any]]:
    """
    Retrieves the history/result of a completed prompt.
    
    Args:
        comfy_url: The base URL of the ComfyUI server
        prompt_id: The prompt ID to retrieve history for
    
    Returns:
        Tuple of (success: bool, history_dict: dict)
    """
    try:
        response = requests.get(f"{comfy_url}/history/{prompt_id}", timeout=10)
        
        if response.status_code == 200:
            history = response.json()
            return True, history
        else:
            return False, {"error": f"Status {response.status_code}"}
    except Exception as e:
        return False, {"error": str(e)}


def poll_generation(comfy_url: str, prompt_id: str, max_wait: int = 300) -> Tuple[bool, str]:
    """
    Polls ComfyUI until generation is complete.
    
    Args:
        comfy_url: The base URL of the ComfyUI server
        prompt_id: The prompt ID to poll
        max_wait: Maximum seconds to wait (default 5 minutes)
    
    Returns:
        Tuple of (success: bool, message_or_error: str)
    """
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        success, history = get_history(comfy_url, prompt_id)
        
        if not success:
            time.sleep(1)
            continue
        
        if prompt_id in history:
            return True, "Generation complete"
        
        time.sleep(1)
    
    return False, f"Generation timed out after {max_wait} seconds"


def get_generated_image(comfy_url: str, prompt_id: str, save_image_node_id: str, output_dir: str) -> Tuple[bool, str]:
    """
    Retrieves the generated image from ComfyUI and saves it locally.
    
    Args:
        comfy_url: The base URL of the ComfyUI server
        prompt_id: The prompt ID
        save_image_node_id: The node ID of the SaveImage node
        output_dir: Local directory to save the image
    
    Returns:
        Tuple of (success: bool, local_image_path_or_error: str)
    """
    success, history = get_history(comfy_url, prompt_id)
    
    if not success:
        return False, "Failed to retrieve history"
    
    if prompt_id not in history:
        return False, "Prompt not found in history"
    
    try:
        prompt_history = history[prompt_id]
        
        if "outputs" not in prompt_history:
            return False, "No outputs in history"
        
        outputs = prompt_history["outputs"]
        
        if save_image_node_id not in outputs:
            return False, f"Save image node {save_image_node_id} not found in outputs"
        
        node_output = outputs[save_image_node_id]
        
        if "images" not in node_output or len(node_output["images"]) == 0:
            return False, "No images in save node output"
        
        image_info = node_output["images"][0]
        image_filename = image_info.get("filename", "")
        image_subfolder = image_info.get("subfolder", "")
        
        if image_subfolder:
            image_url = f"{comfy_url}/view?filename={image_filename}&subfolder={image_subfolder}"
        else:
            image_url = f"{comfy_url}/view?filename={image_filename}"
        
        response = requests.get(image_url, timeout=30)
        
        if response.status_code != 200:
            return False, f"Failed to download image: status {response.status_code}"
        
        os.makedirs(output_dir, exist_ok=True)
        local_path = os.path.join(output_dir, f"generated_{prompt_id}_{image_filename}")
        
        with open(local_path, "wb") as f:
            f.write(response.content)
        
        return True, local_path
    
    except Exception as e:
        return False, f"Error retrieving image: {str(e)}"
