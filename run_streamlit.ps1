# PowerShell script to run Streamlit app without Poetry

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Starting Evidentia AI Streamlit App" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if streamlit is installed
try {
    python -c "import streamlit" 2>$null
    Write-Host "✅ Streamlit is installed" -ForegroundColor Green
} catch {
    Write-Host "❌ Streamlit not found. Installing..." -ForegroundColor Yellow
    pip install streamlit
}

Write-Host ""
Write-Host "🚀 Starting Streamlit on http://localhost:8501" -ForegroundColor Green
Write-Host ""

# Run streamlit
python -m streamlit run src/ui/app.py --server.port 8501 --server.address 0.0.0.0

