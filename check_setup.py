"""
FluxGen - Setup Diagnostics
This script checks if the environment is properly configured for running the app.
"""

import os
import sys
import json
import subprocess
from pathlib import Path

# Color codes for terminal output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"

def print_header(text):
    """Print a formatted header."""
    print(f"\n{BLUE}{'='*70}{RESET}")
    print(f"{BLUE}{text.center(70)}{RESET}")
    print(f"{BLUE}{'='*70}{RESET}\n")

def print_check(name, passed, message=""):
    """Print a check result with color."""
    status = f"{GREEN}✓ PASS{RESET}" if passed else f"{RED}✗ FAIL{RESET}"
    print(f"  {status}  {name}")
    if message:
        print(f"         {message}")

def check_python_version():
    """Check if Python version is 3.8 or higher."""
    print_header("1. Python Version Check")
    version = sys.version_info
    required = (3, 8)
    passed = version >= required
    print_check(
        f"Python {version.major}.{version.minor}.{version.micro}",
        passed,
        f"Required: 3.8+" if not passed else ""
    )
    return passed

def check_packages():
    """Check if required packages are installed."""
    print_header("2. Required Packages Check")
    required_packages = ["streamlit", "pillow", "requests"]
    all_passed = True
    
    for package in required_packages:
        try:
            __import__(package)
            print_check(f"{package}", True)
        except ImportError:
            print_check(f"{package}", False, "Not installed")
            all_passed = False
    
    return all_passed

def check_folders():
    """Check if required folders exist."""
    print_header("3. Required Folders Check")
    required_folders = ["profiles", "outputs", "workflows", "logs"]
    all_passed = True
    
    for folder in required_folders:
        exists = os.path.isdir(folder)
        print_check(f"Folder: {folder}/", exists)
        if not exists:
            all_passed = False
    
    return all_passed

def check_config():
    """Check if config.json exists and is valid."""
    print_header("4. Configuration File Check")
    
    if not os.path.exists("config.json"):
        print_check("config.json exists", False, "File not found")
        return False
    
    try:
        with open("config.json", "r") as f:
            config = json.load(f)
        print_check("config.json exists", True)
        print_check("config.json is valid JSON", True)
        
        # Check for required fields
        required_fields = [
            "comfy_url",
            "workflow_path",
            "output_folder",
            "batch_size",
            "positive_prompt_node_id",
            "reference_image_node_id",
            "save_image_node_id"
        ]
        
        all_fields_present = True
        for field in required_fields:
            if field in config:
                print_check(f"  - {field}", True)
            else:
                print_check(f"  - {field}", False, "Missing from config")
                all_fields_present = False
        
        return all_fields_present
    
    except json.JSONDecodeError as e:
        print_check("config.json is valid JSON", False, f"JSON Error: {e}")
        return False
    except Exception as e:
        print_check("config.json", False, f"Error: {e}")
        return False

def check_workflow_file():
    """Check if the workflow file exists at the configured path."""
    print_header("5. Workflow File Check")
    
    try:
        with open("config.json", "r") as f:
            config = json.load(f)
        
        workflow_path = config.get("workflow_path", "")
        
        if not workflow_path:
            print_check("Workflow path configured", False, "Path is empty in config.json")
            return False
        
        if os.path.exists(workflow_path):
            print_check(f"Workflow file exists", True, f"Path: {workflow_path}")
            
            # Try to validate it's valid JSON
            try:
                with open(workflow_path, "r") as f:
                    json.load(f)
                print_check("Workflow is valid JSON", True)
                return True
            except json.JSONDecodeError:
                print_check("Workflow is valid JSON", False, "JSON parsing failed")
                return False
        else:
            print_check(
                "Workflow file exists",
                False,
                f"Not found at: {workflow_path}\n         Expected: {os.path.abspath(workflow_path)}"
            )
            return False
    
    except Exception as e:
        print_check("Workflow file check", False, f"Error: {e}")
        return False

def check_comfy_connection():
    """Check if ComfyUI server is reachable."""
    print_header("6. ComfyUI Server Connection Check")
    
    try:
        with open("config.json", "r") as f:
            config = json.load(f)
        
        comfy_url = config.get("comfy_url", "http://127.0.0.1:8188")
        
        try:
            import requests
            response = requests.get(f"{comfy_url}/api/", timeout=5)
            
            if response.status_code == 200:
                print_check("ComfyUI server is reachable", True, f"URL: {comfy_url}")
                return True
            else:
                print_check(
                    "ComfyUI server is reachable",
                    False,
                    f"Status code: {response.status_code}"
                )
                return False
        
        except requests.exceptions.ConnectionError:
            print_check(
                "ComfyUI server is reachable",
                False,
                f"Connection refused at {comfy_url}\n         Is ComfyUI running?"
            )
            return False
        
        except requests.exceptions.Timeout:
            print_check(
                "ComfyUI server is reachable",
                False,
                f"Connection timeout at {comfy_url}"
            )
            return False
    
    except Exception as e:
        print_check("ComfyUI connection check", False, f"Error: {e}")
        return False

def check_node_ids():
    """Check if node IDs are configured."""
    print_header("7. ComfyUI Node ID Configuration Check")
    
    try:
        with open("config.json", "r") as f:
            config = json.load(f)
        
        node_ids = {
            "positive_prompt_node_id": "Positive Prompt Node",
            "reference_image_node_id": "Reference Image (LoadImage) Node",
            "save_image_node_id": "Save Image Node"
        }
        
        all_configured = True
        for key, name in node_ids.items():
            value = config.get(key, "")
            if value:
                print_check(f"{name}: {value}", True)
            else:
                print_check(
                    f"{name}",
                    False,
                    "Not configured (empty in config.json)"
                )
                all_configured = False
        
        if not all_configured:
            print(f"\n  {YELLOW}NOTE: You can configure these in the app's System Settings page.{RESET}")
        
        return all_configured
    
    except Exception as e:
        print_check("Node ID check", False, f"Error: {e}")
        return False

def main():
    """Run all diagnostic checks."""
    print_header("FluxGen - Setup Diagnostics")
    
    results = {
        "Python Version": check_python_version(),
        "Packages": check_packages(),
        "Folders": check_folders(),
        "Config": check_config(),
        "Workflow": check_workflow_file(),
        "ComfyUI Connection": check_comfy_connection(),
        "Node IDs": check_node_ids(),
    }
    
    # Summary
    print_header("Diagnostic Summary")
    
    passed_count = sum(1 for v in results.values() if v)
    total_count = len(results)
    
    for check_name, passed in results.items():
        status = f"{GREEN}✓{RESET}" if passed else f"{RED}✗{RESET}"
        print(f"  {status}  {check_name}")
    
    print(f"\n  Result: {passed_count}/{total_count} checks passed\n")
    
    if passed_count == total_count:
        print(f"{GREEN}All checks passed! You're ready to run the app.{RESET}\n")
        print(f"  Next step: Run {BLUE}run_app.bat{RESET} to start the application.\n")
        return 0
    else:
        print(f"{YELLOW}Some checks failed. Please review the issues above.{RESET}\n")
        print(f"  Common issues:\n")
        print(f"  - Workflow file not found: Export your ComfyUI workflow as JSON")
        print(f"    and place it at: workflows/flux_klein_workflow.json\n")
        print(f"  - ComfyUI not reachable: Start your ComfyUI server first\n")
        print(f"  - Node IDs not configured: You can set these in the app's System Settings\n")
        return 1

if __name__ == "__main__":
    exit_code = main()
    input("\nPress Enter to exit...")
    sys.exit(exit_code)
