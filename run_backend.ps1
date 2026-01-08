# PowerShell script to run FastAPI backend without Poetry

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Starting Evidentia AI Backend API" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if uvicorn is installed
try {
    python -c "import uvicorn" 2>$null
    Write-Host "✅ Uvicorn is installed" -ForegroundColor Green
} catch {
    Write-Host "❌ Uvicorn not found. Installing..." -ForegroundColor Yellow
    pip install uvicorn fastapi
}

Write-Host ""
Write-Host "🚀 Starting Backend API on http://localhost:8000" -ForegroundColor Green
Write-Host ""

# Run backend
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

