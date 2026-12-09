@echo off
setlocal
cd /d "%~dp0"
if exist "%~dp0TARO.exe" if not exist "%~dp0VERSAO.sha256" (start "" "%~dp0TARO.exe" %* & exit /b)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0installers\bootstrap.ps1" %*
if errorlevel 1 pause
