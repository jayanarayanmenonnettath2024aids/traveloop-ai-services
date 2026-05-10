@echo off
:: ============================================================
:: Traveloop Adaptive Intelligence Engine — START SERVER
:: Run this every time to start the AI engine.
:: ============================================================

title Traveloop AI Engine - Running on port 8000

echo.
echo  =========================================
echo   Traveloop Adaptive Intelligence Engine
echo   Starting server on http://localhost:8000
echo  =========================================
echo.

:: --- Check venv exists ---
if not exist venv (
    echo [ERROR] Virtual environment not found.
    echo         Please run setup.bat first.
    pause
    exit /b 1
)

:: --- Activate venv ---
call venv\Scripts\activate.bat

:: --- Check .env exists ---
if not exist .env (
    echo [ERROR] .env file not found.
    echo         Please run setup.bat first.
    pause
    exit /b 1
)

:: --- Start server ---
echo [*] Activating virtual environment...
echo [*] Starting FastAPI server with hot-reload...
echo.
echo  Swagger UI:  http://localhost:8000/docs
echo  Health:      http://localhost:8000/health
echo  ReDoc:       http://localhost:8000/redoc
echo.
echo  Press CTRL+C to stop the server.
echo  =========================================
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
