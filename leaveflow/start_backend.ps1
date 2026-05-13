# LeaveFlow — Backend Startup Script (PowerShell)
Set-Location "$PSScriptRoot\backend"

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example — please update DATABASE_URL and SECRET_KEY" -ForegroundColor Yellow
}

if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    python -m venv venv
}

Write-Host "Activating venv and installing dependencies..." -ForegroundColor Cyan
& ".\venv\Scripts\Activate.ps1"
pip install -r requirements.txt --quiet

Write-Host "Starting LeaveFlow backend on http://localhost:8001" -ForegroundColor Green
Write-Host "API docs: http://localhost:8001/docs" -ForegroundColor Green
uvicorn app.main:app --reload --port 8001 --host 0.0.0.0
