@echo off
REM Chernobyl Part 1 - EEVEE test stills (7 frames) into preview\ - about 5 minutes
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist preview mkdir preview
echo CHERNOBYL P1 - STILLS STARTED > status.txt
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=32
set STILLS=1.2,2.6,8,16.5,28.6,37,45
"%BL%" -b --factory-startup -P "%~dp0schern.py" -- "%~dp0preview" 0 1488 > stills_log.txt 2>&1
echo CHERNOBYL P1 - STILLS DONE >> status.txt
