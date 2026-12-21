@echo off
setlocal
cd /d "%~dp0"
echo ========================================
echo       JUNIOR AI DEV - LOCAL MVP
echo ========================================
where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found in PATH.
  echo Install Python 3.8 or newer and enable Add Python to PATH.
  pause
  exit /b 1
)
if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo Created .env from .env.example.
  echo Open .env in Notepad and add your provider API key and GitHub token.
  echo Then run this launcher again.
  start "" notepad.exe "%~dp0.env"
  pause
  exit /b 0
)
echo Starting Junior server on http://localhost:8080
start "Junior AI Dev Server" cmd /k "cd /d "%~dp0" ^&^& python app.py"
ping -n 3 127.0.0.1 >nul
start "" "http://localhost:8080"
echo Browser opened. Keep the server console window running.
endlocal
