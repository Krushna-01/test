@echo off
setlocal

echo ╔══════════════════════════════════════╗
echo ║         EmpFlow — Start All          ║
echo ╚══════════════════════════════════════╝
echo.

set ROOT=%~dp0

:: ── 1. Start backend (FastAPI / uvicorn) ─────────────────────────────────────
echo [1/3] Starting backend  (http://localhost:8000)...
start "EmpFlow Backend" cmd /k "cd /d "%ROOT%empflow\backend" && call venv\Scripts\activate && uvicorn app.main:app --reload --port 8000"

:: Wait for backend to be ready
timeout /t 3 /nobreak >nul

:: ── 2. Start React frontend (Vite dev server) ─────────────────────────────────
echo [2/3] Starting frontend (http://localhost:5173)...
start "EmpFlow Frontend" cmd /k "cd /d "%ROOT%empflow\frontend_react" && npm run dev"

:: Wait a moment
timeout /t 2 /nobreak >nul

:: ── 3. Start desktop agent ────────────────────────────────────────────────────
echo [3/3] Starting desktop agent...

start "EmpFlow Agent" cmd /k "cd /d "%ROOT%empflow\desktop_agent" && pip install -q -r requirements.txt 2>nul && python main.py"
echo      Agent dashboard : http://localhost:8765

echo.
echo ─────────────────────────────────────────
echo   Backend  : http://localhost:8000
echo   Frontend : http://localhost:5173
echo   API Docs : http://localhost:8000/docs
echo   Health   : http://localhost:8000/api/health
echo   Agent UI : http://localhost:8765
echo   Agent    : check system tray (left-click to open dashboard)
echo ─────────────────────────────────────────
echo.
endlocal
