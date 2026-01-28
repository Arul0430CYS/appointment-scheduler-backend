@echo off
echo ========================================================
echo Starting Appointment Scheduler (FastAPI + Uvicorn)
echo ========================================================

REM Check if venv exists
if not exist "venv" (
    echo [ERROR] Virtual environment 'venv' not found.
    echo Please create it first: python -m venv venv
    pause
    exit /b
)

echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

echo [INFO] Installing/Updating dependencies...
pip install -r requirements.txt

echo [INFO] Starting Uvicorn Server...
uvicorn server:app --reload --host 0.0.0.0 --port 8000

pause

