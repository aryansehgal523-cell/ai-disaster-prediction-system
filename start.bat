@echo off
echo Starting Wildfire & Flood Prediction System...
echo.
echo [1/2] Starting Backend Server (FastAPI)...
start "Backend Server" powershell -Command "cd '%~dp0backend'; $env:PYTHONPATH='%~dp0backend'; C:/Users/aryan/AppData/Local/Microsoft/WindowsApps/python3.11.exe -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload"

echo.
echo [2/2] Starting Frontend (React)...
start "Frontend Server" powershell -Command "cd '%~dp0frontend'; npm start"

echo.
echo System is starting up...
echo Backend API: http://localhost:8000
echo Frontend UI: http://localhost:3000
echo.
echo Press any key to exit this launcher...
pause >nul