@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title CCMS - Setup Builder

if not exist "dist\CCMS\CCMS.exe" (
    echo Application build not found. Run build_exe.bat first.
    pause
    exit /b 1
)

set "ISCC="

REM Use ISCC.exe from PATH when available.
where ISCC.exe >nul 2>nul && set "ISCC=ISCC.exe"

REM Prefer Inno Setup 7, including the current 7.1.1 release.
if not defined ISCC if exist "%ProgramFiles%\Inno Setup 7\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 7\ISCC.exe"
if not defined ISCC if exist "%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe"

REM Fall back to Inno Setup 6 for users who still have it installed.
if not defined ISCC if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"

if not defined ISCC (
    echo Inno Setup 7 or Inno Setup 6 was not found.
    echo Install Inno Setup from:
    echo https://jrsoftware.org/isinfo.php
    pause
    exit /b 1
)

REM Read the application version from main.py so the installer always matches the build.
for /f "tokens=3 delims=' " %%V in ('findstr /b "APP_VERSION =" main.py') do set "CCMS_VERSION=%%V"
if not defined CCMS_VERSION (
    echo Could not read APP_VERSION from main.py.
    goto failed
)

if not exist "installer_output" mkdir "installer_output"

echo Building CCMS version %CCMS_VERSION%
echo Using Inno Setup compiler: %ISCC%
"%ISCC%" /DMyAppVersion=%CCMS_VERSION% "installer.iss"
if errorlevel 1 goto failed
if not exist "installer_output\CCMS_Setup.exe" goto failed

echo.
echo SUCCESS: %CD%\installer_output\CCMS_Setup.exe
echo This is the single installer file you can share.
pause
exit /b 0

:failed
echo SETUP BUILD FAILED. Please check the compiler output above.
pause
exit /b 1
