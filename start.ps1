# ============================================
# EmpFlow — Start Complete Development Stack
# Backend + Frontend + Desktop Agent
# ============================================

$root = Split-Path -Parent $MyInvocation.MyCommand.Path

Clear-Host

Write-Host ""
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host "         EMPFLOW DEVELOPMENT STARTER         " -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host ""

# =========================================================
# 1. START BACKEND (FastAPI + Uvicorn)
# =========================================================

Write-Host "[1/3] Starting Backend API Server..." -ForegroundColor Green

$backendPath = Join-Path $root "empflow\backend"

if (-Not (Test-Path $backendPath)) {
    Write-Host "Backend folder not found:" -ForegroundColor Red
    Write-Host $backendPath -ForegroundColor Yellow
    exit
}

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    @"
cd '$backendPath'

if (Test-Path '.\venv\Scripts\Activate.ps1') {
    .\venv\Scripts\Activate.ps1
}

Write-Host 'Starting FastAPI backend...' -ForegroundColor Green

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"@
)

Write-Host "Waiting for backend to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 8

# =========================================================
# AUTO SEED DATABASE
# =========================================================

Write-Host ""
Write-Host "Seeding sample database data..." -ForegroundColor Cyan

$seeded = $false
$attempts = 0
$maxAttempts = 8

while (-not $seeded -and $attempts -lt $maxAttempts) {

    $attempts++

    try {

        $response = Invoke-RestMethod `
            -Uri "http://localhost:8000/api/seed" `
            -Method POST `
            -TimeoutSec 10 `
            -ErrorAction Stop

        Write-Host ""
        Write-Host "Database Seed Successful" -ForegroundColor Green
        Write-Host "Employees : $($response.seeded.employees)" -ForegroundColor White
        Write-Host "Projects  : $($response.seeded.projects)" -ForegroundColor White

        $seeded = $true
    }
    catch {

        Write-Host "Backend not ready yet... retrying ($attempts/$maxAttempts)" -ForegroundColor Yellow
        Start-Sleep -Seconds 3
    }
}

if (-not $seeded) {
    Write-Host ""
    Write-Host "Database seeding skipped." -ForegroundColor Yellow
    Write-Host "Reason: Backend unavailable OR already seeded." -ForegroundColor Yellow
}

# =========================================================
# 2. START FRONTEND (React + Vite)
# =========================================================

Write-Host ""
Write-Host "[2/3] Starting React Frontend..." -ForegroundColor Green

$frontendPath = Join-Path $root "empflow\frontend_react"

if (-Not (Test-Path $frontendPath)) {
    Write-Host "Frontend folder not found:" -ForegroundColor Red
    Write-Host $frontendPath -ForegroundColor Yellow
    exit
}

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    @"
cd '$frontendPath'

Write-Host 'Starting React frontend...' -ForegroundColor Green

npm run dev
"@
)

Start-Sleep -Seconds 3

# =========================================================
# 3. START DESKTOP AGENT
# =========================================================

Write-Host ""
Write-Host "[3/3] Starting Desktop Agent..." -ForegroundColor Green

$agentPath = Join-Path $root "empflow\desktop_agent"

if (-Not (Test-Path $agentPath)) {
    Write-Host "Desktop agent folder not found:" -ForegroundColor Red
    Write-Host $agentPath -ForegroundColor Yellow
    exit
}

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    @"
cd '$agentPath'

Write-Host 'Installing dependencies...' -ForegroundColor Yellow

pip install -q -r requirements.txt

Write-Host 'Starting desktop agent...' -ForegroundColor Green

python main.py
"@
)

# =========================================================
# FINAL STATUS
# =========================================================

Write-Host ""
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host "              EMPFLOW STARTED                " -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Backend API :" -ForegroundColor Green -NoNewline
Write-Host "  http://localhost:8000"

Write-Host "Frontend UI :" -ForegroundColor Green -NoNewline
Write-Host "  http://localhost:5173"

Write-Host "API Docs    :" -ForegroundColor Green -NoNewline
Write-Host "  http://localhost:8000/docs"

Write-Host "Health Check:" -ForegroundColor Green -NoNewline
Write-Host "  http://localhost:8000/api/health"

Write-Host "Desktop API :" -ForegroundColor Green -NoNewline
Write-Host "  http://localhost:8765"

Write-Host ""
Write-Host "Desktop agent running in system tray." -ForegroundColor Yellow
Write-Host "Click tray icon to open dashboard." -ForegroundColor Yellow

Write-Host ""
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host ""