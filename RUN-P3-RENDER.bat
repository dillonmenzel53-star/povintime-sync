@echo off
REM ============================================================
REM  TITANIC PART 3 (FINALE) - full render ONLY
REM  Run this file. Nothing to type. Leave it running.
REM  Files must sit in the Pompeii_RTX_pack folder root, next to
REM  pombase.py:  stitanic3.py, ptit3lines.json, ptit3warp.json
REM  The output folder passed to Blender is ABSOLUTE
REM  (%~dp0renders) so the video lands in THIS folder's
REM  renders\ - a relative path lost a Part 2 video once.
REM ============================================================
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo TITANIC P3 FINALE - FAILED: Blender 5.1 not found in Program Files > status.txt
  echo Blender not found. Tell Muse.
  pause
  exit /b 1
)
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=64

echo TITANIC P3 FINALE - rendering video (long - leave it running)... > status.txt
set MP4=POV_Titanic_Part3_raw.mp4
"%BL%" -b --factory-startup -P stitanic3.py -- "%~dp0renders" 0 2123 > render_log_tit3.txt 2>&1
set MP4=
if exist "%~dp0renders\POV_Titanic_Part3_raw.mp4" if exist "%~dp0renders\POV_Titanic_Part3_raw.mp4.done" (
  echo TITANIC P3 FINALE - DONE: renders\POV_Titanic_Part3_raw.mp4 >> status.txt
  echo DONE. The video is in the renders folder: POV_Titanic_Part3_raw.mp4
) else (
  echo TITANIC P3 FINALE - render FAILED - see render_log_tit3.txt >> status.txt
  echo Render FAILED. See render_log_tit3.txt - tell Muse.
)
pause
