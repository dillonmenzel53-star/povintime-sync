@echo off
REM ============================================================
REM  TITANIC PART 2 (FIXED) - full render ONLY
REM  Run this file. Nothing to type. Leave it running.
REM  Files must sit in the Pompeii_RTX_pack folder root, next to
REM  pombase.py:  stitanic2.py, ptit2lines.json, ptit2warp.json
REM  The output folder passed to Blender is ABSOLUTE
REM  (%~dp0renders) so the video lands in THIS folder's
REM  renders\ - the relative path last time lost the video.
REM ============================================================
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo TITANIC P2 FIXED - FAILED: Blender 5.1 not found in Program Files > status.txt
  echo Blender not found. Tell Muse.
  pause
  exit /b 1
)
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=64

echo TITANIC P2 FIXED - rendering video (long - leave it running)... > status.txt
set MP4=POV_Titanic_Part2_raw.mp4
"%BL%" -b --factory-startup -P stitanic2.py -- "%~dp0renders" 0 1898 > render_log_tit2.txt 2>&1
set MP4=
if exist "%~dp0renders\POV_Titanic_Part2_raw.mp4" if exist "%~dp0renders\POV_Titanic_Part2_raw.mp4.done" (
  echo TITANIC P2 FIXED - DONE: renders\POV_Titanic_Part2_raw.mp4 >> status.txt
  echo DONE. The video is in the renders folder: POV_Titanic_Part2_raw.mp4
) else (
  echo TITANIC P2 FIXED - render FAILED - see render_log_tit2.txt >> status.txt
  echo Render FAILED. See render_log_tit2.txt - tell Muse.
)
pause
