@echo off
REM One-command launcher for VLPR-TVD (Windows).
REM Opens two terminal windows: one for the API, one for the frontend.
setlocal
set ROOT=%~dp0

echo ==^> Backend setup
cd /d "%ROOT%backend-final"
if not exist ".venv" (
  python -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install -q --upgrade pip
pip install -q -r requirements.txt
if not exist ".env" copy .env.example .env >nul
python manage.py migrate --noinput

echo ==^> Launching Django API window (http://127.0.0.1:8000)
start "VLPR-TVD API" cmd /k "cd /d %ROOT%backend-final && call .venv\Scripts\activate.bat && python manage.py runserver 127.0.0.1:8000"

echo ==^> Frontend setup
cd /d "%ROOT%frontend-final"
if not exist ".env" copy .env.example .env >nul
if not exist "node_modules" (
  call npm install
)
echo ==^> Launching React dev server window (http://localhost:5173)
start "VLPR-TVD Web" cmd /k "cd /d %ROOT%frontend-final && npm run dev"

echo.
echo ============================================================
echo  VLPR-TVD starting in two new windows:
echo    Frontend : http://localhost:5173
echo    API      : http://127.0.0.1:8000/api/
echo    Admin    : http://127.0.0.1:8000/admin/
echo  Close those windows to stop the servers.
echo ============================================================
endlocal
