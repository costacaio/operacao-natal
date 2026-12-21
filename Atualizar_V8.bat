@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python atualizar_v8.py %*
) else (
  py -3 atualizar_v8.py %*
)
pause
