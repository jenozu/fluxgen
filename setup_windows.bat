@echo off
REM ============================================================================
REM FluxGen - Windows Setup Script
REM ============================================================================
REM This script sets up the project environment on Windows by:
REM - Creating a virtual environment (.venv)
REM - Activating the virtual environment
REM - Upgrading pip
REM - Installing dependencies from requirements.txt
REM - Creating required folders
REM - Creating a default config.json if missing
REM ============================================================================

echo.
echo ============================================================================
echo FluxGen - Setup
echo ============================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH.
    echo Please install Python 3.8+ from https://www.python.org/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

echo [1/6] Python found. Creating virtual environment...
python -m venv .venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment.
    pause
    exit /b 1
)

echo [2/6] Activating virtual environment...
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment.
    pause
    exit /b 1
)

echo [3/6] Upgrading pip...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo WARNING: pip upgrade failed, but continuing...
)

echo [4/6] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)

echo [5/6] Creating required folders...
if not exist "profiles" mkdir profiles
if not exist "outputs" mkdir outputs
if not exist "workflows" mkdir workflows
if not exist "logs" mkdir logs

echo [6/6] Setting up default config.json...
if not exist "config.json" (
    (
        echo {
        echo     "comfy_url": "http://127.0.0.1:8188",
        echo     "workflow_path": "workflows/flux_klein_workflow.json",
        echo     "output_folder": "outputs",
        echo     "batch_size": 1,
        echo     "positive_prompt_node_id": "",
        echo     "reference_image_node_id": "",
        echo     "save_image_node_id": ""
        echo }
    ) > config.json
    echo Created default config.json
) else (
    echo config.json already exists
)

echo.
echo ============================================================================
echo Setup Complete!
echo ============================================================================
echo.
echo NEXT STEPS:
echo.
echo 1. Export your ComfyUI workflow as JSON (Save API Format in ComfyUI)
echo 2. Place the workflow JSON file in: workflows\flux_klein_workflow.json
echo 3. Start your ComfyUI server (usually: python main.py --listen 0.0.0.0)
echo 4. Run: check_setup.bat (to verify everything is configured correctly)
echo 5. Run: run_app.bat (to start the Streamlit app)
echo 6. In the app, go to System Settings and enter your ComfyUI node IDs
echo.
echo ============================================================================
echo.
pause
