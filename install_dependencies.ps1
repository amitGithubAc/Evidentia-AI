# PowerShell script to install all dependencies

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Installing Evidentia AI Dependencies" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

$packages = @(
    "streamlit",
    "fastapi",
    "uvicorn[standard]",
    "requests",
    "pydantic",
    "python-dotenv"
)

foreach ($package in $packages) {
    Write-Host "Installing $package..." -ForegroundColor Yellow
    pip install $package
}

Write-Host ""
Write-Host "✅ All dependencies installed!" -ForegroundColor Green
Write-Host ""
Write-Host "Now you can run:" -ForegroundColor Cyan
Write-Host "  .\run_streamlit.ps1    - Start frontend" -ForegroundColor White
Write-Host "  .\run_backend.ps1       - Start backend" -ForegroundColor White
Write-Host ""

