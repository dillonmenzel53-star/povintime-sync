@echo off
REM ============================================================
REM  VIETNAM PART 1 - full render (v1 raw)
REM  sviet1.py - Tet Offensive firebase/patrol/ambush, modeled
REM  on spom3.py. Stills approved by Dillon (viet1-stills-1,
REM  collision gate 363 frames 0 problems on the PC).
REM  Frame range 138 1991: Blender renders frames 138..1990,
REM  the range pviet1comp.py expects (F0=138, LAST=1990).
REM  Output: renders\POV_Vietnam_Part1_v1_raw.mp4
REM ============================================================
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo VIETNAM P1 - FAILED: Blender 5.1 not found in Program Files > status-vietnam.txt
  echo VIETNAM P1 - FAILED: Blender not found - see status-vietnam.txt > status.txt
  exit /b 1
)
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=64
if not exist "%~dp0renders" mkdir "%~dp0renders"

echo VIETNAM P1 - render STARTED: frames 138..1990 to renders\POV_Vietnam_Part1_v1_raw.mp4 > status-vietnam.txt
echo VIETNAM P1 - rendering video (long - leave it running)... > status.txt
set MP4=POV_Vietnam_Part1_v1_raw.mp4
"%BL%" -b --factory-startup -P sviet1.py -- "%~dp0renders" 138 1991 > render_log_viet1.txt 2>&1
set MP4=
if exist "%~dp0renders\POV_Vietnam_Part1_v1_raw.mp4" if exist "%~dp0renders\POV_Vietnam_Part1_v1_raw.mp4.done" (
  for %%F in ("%~dp0renders\POV_Vietnam_Part1_v1_raw.mp4") do echo VIETNAM P1 - DONE: renders\POV_Vietnam_Part1_v1_raw.mp4 frames=1853 bytes=%%~zF >> status-vietnam.txt
  echo VIETNAM P1 - DONE: renders\POV_Vietnam_Part1_v1_raw.mp4 >> status.txt
) else (
  echo VIETNAM P1 - render FAILED - see render_log_viet1.txt >> status-vietnam.txt
  echo VIETNAM P1 - render FAILED - see render_log_viet1.txt >> status.txt
)
