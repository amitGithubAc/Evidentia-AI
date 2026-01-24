# PowerShell script to start Qdrant using Docker

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Starting Qdrant Vector Database" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is running
try {
    docker ps | Out-Null
    Write-Host "✅ Docker is running" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker is not running!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please start Docker Desktop and try again." -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "🚀 Starting Qdrant container..." -ForegroundColor Green
Write-Host ""

# Check if Qdrant container already exists
$existing = docker ps -a --filter "name=qdrant" --format "{{.Names}}"
if ($existing -eq "qdrant") {
    Write-Host "📦 Qdrant container exists, starting it..." -ForegroundColor Yellow
    docker start qdrant
} else {
    Write-Host "📦 Creating new Qdrant container..." -ForegroundColor Yellow
    docker run -d --name qdrant -p 6333:6333 -p 6334:6334 qdrant/qdrant
}

Write-Host ""
Write-Host "⏳ Waiting for Qdrant to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Check if Qdrant is running
try {
    $response = Invoke-WebRequest -Uri "http://localhost:6333/health" -TimeoutSec 2 -UseBasicParsing
    Write-Host "✅ Qdrant is running successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "📍 Qdrant Dashboard: http://localhost:6333/dashboard" -ForegroundColor Cyan
    Write-Host "📍 Qdrant API: http://localhost:6333" -ForegroundColor Cyan
    Write-Host ""
} catch {
    Write-Host "⚠️ Qdrant container started but not responding yet." -ForegroundColor Yellow
    Write-Host "   Please wait a few seconds and check: http://localhost:6333/health" -ForegroundColor Yellow
}

Write-Host "============================================================" -ForegroundColor Cyan

