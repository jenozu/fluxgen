@echo off
REM ============================================================================
REM FluxGen - Setup Diagnostics Script
REM ============================================================================
REM This script activates the virtual environment and runs the diagnostics.
REM ============================================================================

echo.
echo ============================================================================
echo FluxGen - Setup Diagnostics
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

REM Run the diagnostic script
python check_setup.py

REM Keep the window open to see results
if errorlevel 1 (
    echo.
    echo Diagnostics completed with errors. Please review the output above.
) else (
    echo.
    echo Diagnostics completed successfully!
)

pause
