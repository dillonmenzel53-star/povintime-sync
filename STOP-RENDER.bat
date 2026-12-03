@echo off
REM Stop the running Chernobyl 3D render (Dillon's order 2026-12-03: Chernobyl is done).
setlocal
cd /d "%~dp0"
echo STOP - killing blender render > status-stop.txt
taskkill /IM blender.exe /F >> status-stop.txt 2>&1
echo STOP - done >> status-stop.txt
endlocal
