@echo off
:: ============================================================
:: Traveloop Adaptive Intelligence Engine — ONE-TIME SETUP
:: Run this ONCE before starting the server for the first time.
:: ============================================================

title Traveloop AI Engine - Setup

echo.
echo  =========================================
echo   Traveloop Adaptive Intelligence Engine
echo   ONE-TIME SETUP
echo  =========================================
echo.

:: --- Check Python ---
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.11+
    echo         Download: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo [OK] Python found:
python --version

:: --- Create virtual environment ---
echo.
echo [1/4] Creating virtual environment...
if exist venv (
    echo        venv already exists, skipping creation.
) else (
    python -m venv venv
    echo        Virtual environment created.
)

:: --- Activate venv ---
call venv\Scripts\activate.bat

:: --- Install dependencies ---
echo.
echo [2/4] Installing dependencies from requirements.txt...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] Dependency installation failed.
    pause
    exit /b 1
)
echo [OK] All dependencies installed.

:: --- Copy .env if not exists ---
echo.
echo [3/4] Checking environment file...
if exist .env (
    echo [OK] .env already exists.
) else (
    copy .env.example .env >nul
    echo [OK] .env created from .env.example
    echo.
    echo  *** IMPORTANT ***
    echo  Open .env and add your OPENROUTER_API_KEY (free at https://openrouter.ai)
    echo  ******************
)

:: --- Quick import check ---
echo.
echo [4/4] Running import smoke test...
python -c "from app.main import app; print('  [OK] App imports successfully')"
if errorlevel 1 (
    echo [ERROR] Import check failed. Check the error above.
    pause
    exit /b 1
)

echo.
echo  =========================================
echo   SETUP COMPLETE!
echo  =========================================
echo.
echo  Next steps:
echo    1. Edit .env and add your OPENROUTER_API_KEY
echo    2. Double-click startup.bat to start the server
echo    3. Open http://localhost:8000/docs in your browser
echo.
pause
