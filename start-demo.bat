@echo off
setlocal
cd /d "%~dp0"
if not exist "frontend\node_modules" (
 echo First run: cd frontend ^&^& npm install
 pause
 exit /b 1
)
start "DETARA Django API" cmd /k ""%~dp0backend\run-backend.bat""
start "DETARA Next.js" cmd /k ""%~dp0frontend\run-frontend.bat""
echo Next.js: http://localhost:3000
 echo Django API: http://127.0.0.1:8000/api/v1/health
pause
