@echo off
REM ============================================================
REM  POMPEII PART 2 - MOVEMENT PASS render (v2 raw)
REM  Uses the revised spom2.py (movement pass, 2026-12-01):
REM  camera values + gesture timing only, same story/lines.
REM  Frame range 138 2112 = spom2.py defaults (STRA start /
REM  SHORE end): Blender renders frames 138..2111, the range
REM  ppom2comp.py expects (F0=138). The old RENDER_POMPEII.bat
REM  override (126 1653) is NOT used.
REM  Output is a NEW file: renders\POV_Pompeii_Part2_v2_raw.mp4
REM  The dead fragment POV_Pompeii_Part2_raw.mp4 (render died
REM  ~frame 205, no .done) is never overwritten.
REM  FIRE ONLY after the Pompeii Part 1 render has finished.
REM ============================================================
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo POMPEII P2 V2 - FAILED: Blender 5.1 not found in Program Files > status-pompeii.txt
  echo POMPEII P2 V2 - FAILED: Blender not found - see status-pompeii.txt > status.txt
  exit /b 1
)
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=64
if not exist "%~dp0renders" mkdir "%~dp0renders"

echo POMPEII P2 V2 - render STARTED: frames 138..2111 to renders\POV_Pompeii_Part2_v2_raw.mp4 > status-pompeii.txt
echo POMPEII P2 V2 - rendering video (long - leave it running)... > status.txt
set MP4=POV_Pompeii_Part2_v2_raw.mp4
"%BL%" -b --factory-startup -P spom2.py -- "%~dp0renders" 138 2112 > render_log_pom2v2.txt 2>&1
set MP4=
if exist "%~dp0renders\POV_Pompeii_Part2_v2_raw.mp4" if exist "%~dp0renders\POV_Pompeii_Part2_v2_raw.mp4.done" (
  for %%F in ("%~dp0renders\POV_Pompeii_Part2_v2_raw.mp4") do echo POMPEII P2 V2 - DONE: renders\POV_Pompeii_Part2_v2_raw.mp4 frames=1974 bytes=%%~zF >> status-pompeii.txt
  echo POMPEII P2 V2 - DONE: renders\POV_Pompeii_Part2_v2_raw.mp4 >> status.txt
) else (
  echo POMPEII P2 V2 - render FAILED - see render_log_pom2v2.txt >> status-pompeii.txt
  echo POMPEII P2 V2 - render FAILED - see render_log_pom2v2.txt >> status.txt
)
