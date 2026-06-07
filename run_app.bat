@echo off
REM ============================================================================
REM FluxGen - Run Application Script
REM ============================================================================
REM This script activates the virtual environment and launches the Streamlit app.
REM ============================================================================

echo.
echo ============================================================================
echo FluxGen - Starting Application
echo ============================================================================
echo.

REM Check if virtual environment exists
if not exist ".venv" (
    echo ERROR: Virtual environment not found.
    echo Please run setup_windows.bat first.
    pause
    exit /b 1
)

REM Activate virtual environment
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment.
    pause
    exit /b 1
)

echo Launching Streamlit app...
echo.
echo The app will open in your web browser shortly.
echo If it doesn't, manually visit: http://localhost:8501
echo.
echo To stop the app, press Ctrl+C in this terminal.
echo.

REM Run the Streamlit app
streamlit run app.py

REM If streamlit fails, keep the window open to see the error
if errorlevel 1 (
    echo.
    echo ERROR: Failed to start the application.
    echo Please check the error messages above.
    pause
    exit /b 1
)
