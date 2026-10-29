@echo off
title SmartGuard Server (Mobile & Web)
echo ============================================================
echo           SMARTGUARD SURVEILLANCE & AI SERVER
echo ============================================================
echo.
cd /d "%~dp0"

if exist "venv\Scripts\python.exe" (
    venv\Scripts\python.exe run.py
) else (
    python run.py
)

pause
