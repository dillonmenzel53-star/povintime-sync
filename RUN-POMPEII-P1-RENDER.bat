@echo off
REM ============================================================
REM  POMPEII PART 1 - corrected full render (v4 raw)
REM  Frame range 138 2058 = spom.py defaults (HOME start /
REM  STREET end): Blender renders frames 138..2057, exactly
REM  the range ppom1comp.py requires (F0=138, raw 138..2057).
REM  The old RENDER_POMPEII.bat overrode 126 1729 and cut the
REM  final ~11 s (climax to vote) - do NOT use that range.
REM  Output is a NEW file: renders\POV_Pompeii_Part1_v4_raw.mp4
REM  The v3 raw is never overwritten.
REM ============================================================
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo POMPEII P1 V4 - FAILED: Blender 5.1 not found in Program Files > status-pompeii.txt
  echo POMPEII P1 V4 - FAILED: Blender not found - see status-pompeii.txt > status.txt
  exit /b 1
)
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=64
if not exist "%~dp0renders" mkdir "%~dp0renders"

echo POMPEII P1 V4 - render STARTED: frames 138..2057 to renders\POV_Pompeii_Part1_v4_raw.mp4 > status-pompeii.txt
echo POMPEII P1 V4 - rendering video (long - leave it running)... > status.txt
set MP4=POV_Pompeii_Part1_v4_raw.mp4
"%BL%" -b --factory-startup -P spom.py -- "%~dp0renders" 138 2058 > render_log_pom1v4.txt 2>&1
set MP4=
if exist "%~dp0renders\POV_Pompeii_Part1_v4_raw.mp4" if exist "%~dp0renders\POV_Pompeii_Part1_v4_raw.mp4.done" (
  for %%F in ("%~dp0renders\POV_Pompeii_Part1_v4_raw.mp4") do echo POMPEII P1 V4 - DONE: renders\POV_Pompeii_Part1_v4_raw.mp4 frames=1920 bytes=%%~zF >> status-pompeii.txt
  echo POMPEII P1 V4 - DONE: renders\POV_Pompeii_Part1_v4_raw.mp4 >> status.txt
) else (
  echo POMPEII P1 V4 - render FAILED - see render_log_pom1v4.txt >> status-pompeii.txt
  echo POMPEII P1 V4 - render FAILED - see render_log_pom1v4.txt >> status.txt
)
