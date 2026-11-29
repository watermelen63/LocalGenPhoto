@echo off
cd /d "%~dp0"
if not exist ".setup-done" goto setup
if not exist ".venv\Scripts\pythonw.exe" goto setup
start "" ".venv\Scripts\pythonw.exe" -m LocalGenPhoto
exit /b 0
:setup
start "" powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup\setup.ps1"
