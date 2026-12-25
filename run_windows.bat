@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

set "PYTHON_CMD="
where py >nul 2>nul
if not errorlevel 1 set "PYTHON_CMD=py -3.13"
if not defined PYTHON_CMD (
  where python >nul 2>nul
  if not errorlevel 1 set "PYTHON_CMD=python"
)
if not defined PYTHON_CMD (
  where python3 >nul 2>nul
  if not errorlevel 1 set "PYTHON_CMD=python3"
)

if not defined PYTHON_CMD (
  echo [ERROR] Python command was not found.
  echo Install Python 3.13 from python.org and enable "Add python.exe to PATH".
  echo Then close this window and run this file again.
  pause
  exit /b 1
)

echo Using Python command: %PYTHON_CMD%
%PYTHON_CMD% --version
if errorlevel 1 goto python_error
%PYTHON_CMD% -m pip install --upgrade pip
if errorlevel 1 goto pip_error
%PYTHON_CMD% -m pip install -r requirements.txt
if errorlevel 1 goto pip_error
%PYTHON_CMD% main.py
if errorlevel 1 echo The application closed with an error. Please share the message above.
goto end

:python_error
echo [ERROR] Python was found but could not run. Check your Python installation and PATH.
goto end
:pip_error
echo [ERROR] Could not install required packages. Check internet access and try again.
:end
pause
