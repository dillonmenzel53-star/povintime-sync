@echo off
REM ============================================================
REM  TITANIC PART 2 - WATER FIX 2: collision check first, then
REM  re-render ONLY the Scotland Road segment (frames 387-966,
REM  story 14-36 s) with the fixed water: lighter glossier blue
REM  sheet, full corridor width, depth 0.20 -> 0.46 monotonic.
REM  Run this file. Nothing to type. Leave it running.
REM  Files must sit in the Pompeii_RTX_pack folder root, next to
REM  pombase.py:  stitanic2.py, ptit2lines.json, ptit2warp.json
REM  The output folder passed to Blender is ABSOLUTE
REM  (%~dp0renders) so the video lands in THIS folder's renders\
REM ============================================================
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo TITANIC P2 WATER FIX - FAILED: Blender 5.1 not found in Program Files > status.txt
  echo Blender not found. Tell Muse.
  pause
  exit /b 1
)
if not exist renders mkdir renders
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=64
echo TITANIC P2 WATER FIX - collision check running... > status.txt
set CHECK=1
"%BL%" -b --factory-startup -P "%~dp0stitanic2.py" -- "%~dp0renders" 0 1898 5 > check-p2-waterfix-log.txt 2>&1
set CHECK=
findstr /C:"0 problems" check-p2-waterfix-log.txt >nul
if errorlevel 1 (
  echo TITANIC P2 WATER FIX - ABORTED: collision check failed, see check-p2-waterfix-log.txt > status.txt
  type status.txt
  pause
  exit /b 1
)
echo TITANIC P2 WATER FIX - check passed, rendering Scotland Road segment 387-966... >> status.txt
set MP4=POV_Titanic_Part2_roadfix.mp4
if exist "%~dp0renders\POV_Titanic_Part2_roadfix.mp4.done" del "%~dp0renders\POV_Titanic_Part2_roadfix.mp4.done"
"%BL%" -b --factory-startup -P "%~dp0stitanic2.py" -- "%~dp0renders" 387 966 > render_log_tit2_waterfix.txt 2>&1
set MP4=
if exist "%~dp0renders\POV_Titanic_Part2_roadfix.mp4" if exist "%~dp0renders\POV_Titanic_Part2_roadfix.mp4.done" (
  echo TITANIC P2 WATER FIX - DONE: renders\POV_Titanic_Part2_roadfix.mp4 >> status.txt
  echo DONE. The segment is in the renders folder: POV_Titanic_Part2_roadfix.mp4
) else (
  echo TITANIC P2 WATER FIX - FAILED: see render_log_tit2_waterfix.txt >> status.txt
  echo Render FAILED. See render_log_tit2_waterfix.txt - tell Muse.
)
type status.txt
pause
