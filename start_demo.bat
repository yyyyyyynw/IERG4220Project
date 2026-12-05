@echo off
rem AuthLab demo launcher (Windows). Double-click this file, or run it in a terminal.
rem   start_demo.bat        -> start with the existing demo database
rem   start_demo.bat clean  -> delete the demo database first, then start fresh
cd /d "%~dp0"
if /i "%~1"=="clean" (
  del /q demo.sqlite3 demo.sqlite3-wal demo.sqlite3-shm 2>nul
  echo Demo database reset.
)
set AUTHLAB_DB=%~dp0demo.sqlite3
set AUTHLAB_SHOW_RECOVERY_LINK=1
echo.
echo   AuthLab is starting. Open this URL in Chrome:
echo.
echo       http://localhost:5010
echo.
echo   Keep this window open. Press Ctrl+C to stop.
echo.
".venv\Scripts\python.exe" run.py
pause
