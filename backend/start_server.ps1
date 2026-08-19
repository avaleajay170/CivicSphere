# CivicSphere Server Startup Script
# Run this script to start the CivicSphere application

Write-Host "🚀 Starting CivicSphere Application..." -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "✓ Checking Python..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
Write-Host "  $pythonVersion" -ForegroundColor Green
Write-Host ""

# Check MongoDB
Write-Host "✓ Checking MongoDB Service..." -ForegroundColor Yellow
$mongoService = Get-Service -Name MongoDB -ErrorAction SilentlyContinue
if ($mongoService -and $mongoService.Status -eq 'Running') {
    Write-Host "  MongoDB is running ✓" -ForegroundColor Green
} else {
    Write-Host "  ⚠️  MongoDB is not running!" -ForegroundColor Red
    Write-Host "  Starting MongoDB service..." -ForegroundColor Yellow
    Start-Service -Name MongoDB
    Start-Sleep -Seconds 2
    Write-Host "  MongoDB started ✓" -ForegroundColor Green
}
Write-Host ""

# Check .env file
Write-Host "✓ Checking configuration..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "  .env file found ✓" -ForegroundColor Green
    
    # Check if API key is configured
    $envContent = Get-Content ".env" -Raw
    if ($envContent -match "ANTHROPIC_API_KEY=sk-ant-") {
        Write-Host "  Anthropic API key configured ✓" -ForegroundColor Green
    } else {
        Write-Host "  ⚠️  Anthropic API key not configured" -ForegroundColor Yellow
        Write-Host "  AI classification will use fallback mode" -ForegroundColor Yellow
    }
} else {
    Write-Host "  ⚠️  .env file not found!" -ForegroundColor Red
    Write-Host "  Creating from template..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "  Please edit .env and add your ANTHROPIC_API_KEY" -ForegroundColor Yellow
}
Write-Host ""

# Start Flask server
Write-Host "🌐 Starting Flask server..." -ForegroundColor Cyan
Write-Host "  Server will be available at: http://127.0.0.1:5000" -ForegroundColor Green
Write-Host "  Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host ""

python app.py

