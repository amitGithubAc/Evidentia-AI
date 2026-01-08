@echo off
echo ============================================================
echo   Evidentia AI - Starting Services
echo ============================================================
echo.

REM Check if poetry is available
where poetry >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Poetry is not installed or not in PATH
    echo Please install Poetry: https://python-poetry.org/docs/#installation
    pause
    exit /b 1
)

REM Start backend in new window
echo Starting Backend API...
start "Evidentia AI Backend" cmd /k "poetry run uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000"

REM Wait a bit for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend in new window
echo Starting Streamlit Frontend...
start "Evidentia AI Frontend" cmd /k "poetry run streamlit run src/ui/app.py"

echo.
echo ============================================================
echo   Services Started!
echo ============================================================
echo.
echo Backend API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo Frontend UI: http://localhost:8501
echo.
echo Two windows have been opened - one for backend, one for frontend
echo Close both windows to stop the services
echo.
pause

