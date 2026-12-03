@echo off

cd /d "%~dp0"

start "" "%~dp0venv\Scripts\pythonw.exe" "%~dp0web\app.py"

timeout /t 4 /nobreak >nul

start "" "http://127.0.0.1:5000"