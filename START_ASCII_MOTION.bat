@echo off
setlocal
cd /d "%~dp0"
title ASCII MOTION - Local PC

where python >nul 2>nul
if errorlevel 1 (
  echo Python 3.11 or newer was not found.
  echo Install Python from https://www.python.org/downloads/ and enable Add Python to PATH.
  pause
  exit /b 1
)

where ffmpeg >nul 2>nul
if errorlevel 1 (
  echo FFmpeg was not found in PATH.
  echo Install FFmpeg and add its bin folder to PATH.
  echo Guide: https://ffmpeg.org/download.html
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo Creating the local Python environment...
  python -m venv .venv
  if errorlevel 1 goto failed
)

set "PATH=%CD%\.venv\Scripts;%PATH%"

echo Installing or updating required packages...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r "tools\ascii-motion\requirements.txt"
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install -r "tools\ascii-motion\web\requirements.txt"
if errorlevel 1 goto failed

echo.
echo ASCII MOTION is starting. Keep this window open.
start "" http://127.0.0.1:8000
".venv\Scripts\python.exe" "tools\ascii-motion\web\app.py"
goto end

:failed
echo.
echo Setup failed. Read the error above.
pause
:end
endlocal
