@echo off
REM Start soft title-fix + limit-keeper in background (guest offline-auth)
set ROOT=%~dp0
start "hys-title-fix" /MIN powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%title-fix.ps1"
start "hys-limit-keeper" /MIN powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%limit-keeper.ps1"
echo keepers started
