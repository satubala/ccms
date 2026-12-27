@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title CCMS - EXE Builder
set "PY="
where py >nul 2>nul && set "PY=py -3.13"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
  echo Python 3.13 was not found. Install Python 3.13 x64 and enable PATH.
  pause
  exit /b 1
)
echo Checking Python version...
%PY% -c "import sys; print(sys.version)"
if errorlevel 1 goto failed
echo Installing build dependencies...
%PY% -m pip install --upgrade pip
if errorlevel 1 goto failed
%PY% -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto failed
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
echo Building standalone application folder (not a huge one-file EXE)...
%PY% -m PyInstaller --noconfirm --clean --windowed --onedir --name CCMS --icon "assets\ccms_logo.ico" --add-data "assets\ccms_logo.png;assets" --collect-all googleapiclient --collect-all google_auth_oauthlib --collect-all google.auth main.py
if errorlevel 1 goto failed
if not exist "dist\CCMS\CCMS.exe" goto failed
echo.
echo SUCCESS. Application folder: %CD%\dist\CCMS
echo Now run build_setup.bat to create one shareable Setup.exe.
echo The recipient does NOT need Python installed.
pause
exit /b 0
:failed
echo.
echo BUILD FAILED. Please send a screenshot of this window.
pause
exit /b 1
