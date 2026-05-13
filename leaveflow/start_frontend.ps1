# LeaveFlow — Frontend Startup Script (PowerShell)
Set-Location "$PSScriptRoot\frontend"

if (-not (Test-Path "node_modules")) {
    Write-Host "Installing npm dependencies..." -ForegroundColor Cyan
    npm install
}

Write-Host "Starting LeaveFlow frontend on http://localhost:5174" -ForegroundColor Green
npm run dev
