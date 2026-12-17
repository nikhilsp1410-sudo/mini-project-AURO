@echo off
title AURO Campus Portal Launcher
echo ============================================================
echo   AURO — Autonomous University Resource Orchestrator
echo   Starting Backend (FastAPI + MongoDB) & Frontend (Vite)...
echo ============================================================
echo.

REM 1. Ensure local MongoDB service is started (ignore error if already running)
net start MongoDB >nul 2>&1

REM 2. Start FastAPI Backend in a new window on port 8000
echo [1/2] Starting FastAPI Backend on http://localhost:8000 ...
start "AURO Backend (Port 8000)" cmd /k "cd /d "d:\mini project\demo\backend" && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000"

REM 3. Start React Vite Frontend in a new window on port 5173
echo [2/2] Starting React Frontend on http://localhost:5173 ...
start "AURO Frontend (Port 5173)" cmd /k "cd /d "d:\mini project\demo\frontend" && npm run dev"

REM 4. Wait 3 seconds and open the portal in browser
timeout /t 3 /nobreak >nul
start http://localhost:5173

echo.
echo Both servers launched! You can close this launcher window.
pause
