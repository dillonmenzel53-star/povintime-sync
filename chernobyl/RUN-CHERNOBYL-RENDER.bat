@echo off
REM Chernobyl Part 1 - full EEVEE render, frames 0..1487 (0-49.6 s) to renders\POV_Chernobyl_Part1_v4_raw.mp4
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist renders mkdir renders
echo CHERNOBYL P1 - RENDER STARTED: frames 0..1487 > status.txt
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=48
set MP4=POV_Chernobyl_Part1_v4_raw.mp4
"%BL%" -b --factory-startup -P "%~dp0schern.py" -- "%~dp0renders" 0 1488 > render_log.txt 2>&1
if exist "renders\POV_Chernobyl_Part1_v4_raw.mp4.done" (echo CHERNOBYL P1 - DONE: renders\POV_Chernobyl_Part1_v4_raw.mp4 >> status.txt) else (echo CHERNOBYL P1 - FAILED - see render_log.txt >> status.txt)
