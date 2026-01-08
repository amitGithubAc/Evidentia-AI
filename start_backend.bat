@echo off
echo ============================================================
echo   Starting Evidentia AI Backend API
echo ============================================================
echo.

REM Check if uvicorn is installed
python -c "import uvicorn" 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Installing uvicorn and fastapi...
    pip install uvicorn fastapi
)

echo.
echo Starting backend on http://localhost:8000
echo API Docs will be available at http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop
echo ============================================================
echo.

python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

pause

