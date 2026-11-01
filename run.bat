@echo off
cd /d "%~dp0"

if not exist frontend\node_modules (
  echo Installing frontend packages...
  cd frontend && call npm install && cd ..
)

if exist venv\Scripts\python.exe (set PY=..\venv\Scripts\python.exe) else (set PY=python)

start "Solitaire backend" cmd /k "cd backend && %PY% -m api.app"
start "Solitaire frontend" cmd /k "cd frontend && npm run dev"

timeout /t 5 >nul
start http://localhost:5173