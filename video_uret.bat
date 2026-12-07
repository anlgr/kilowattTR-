@echo off
chcp 65001 >nul
echo ======================================================
echo   KilowattTR - 9:16 Short / Reels Video Ureticisi
echo ======================================================
cd /d "%~dp0video_uretim"

set "PY_CMD=python"
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set "PY_CMD=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
)

"%PY_CMD%" short_uretici.py
echo.
pause
