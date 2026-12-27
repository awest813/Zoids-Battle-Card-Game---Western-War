@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\run_recomp.ps1" %*
if errorlevel 1 (
    echo.
    echo Launch failed. Review the error message above.
    pause
    exit /b 1
)
