@echo off
REM ============================================================
REM  POMPEII PART 3 (FINALE) - test stills, then full render
REM  spom3.py (movement-pass pacing, modeled on spom2.py).
REM  STILLS first: 6 story-time stills (10/32/44/58/67/80 s)
REM  into preview\stills3 (fresh folder - stills runs skip
REM  frames whose PNG already exists).
REM  Frame range 138 2584 = spom3.py warp contract: Blender
REM  renders frames 138..2583, the range ppom3comp.py expects
REM  (F0=138, LAST=2583). Output: renders\POV_Pompeii_Part3_v1_raw.mp4
REM  FIRE ONLY after the Part 2 render has finished.
REM ============================================================
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo POMPEII P3 - FAILED: Blender 5.1 not found in Program Files > status-pompeii.txt
  echo POMPEII P3 - FAILED: Blender not found - see status-pompeii.txt > status.txt
  exit /b 1
)
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=64
if not exist "%~dp0renders" mkdir "%~dp0renders"
if not exist "%~dp0preview" mkdir "%~dp0preview"
if exist "%~dp0preview\stills3" rmdir /s /q "%~dp0preview\stills3"
mkdir "%~dp0preview\stills3"

echo POMPEII P3 - STILLS STARTED: 6 test stills to preview\stills3 > status-pompeii.txt
echo POMPEII P3 - rendering test stills... > status.txt
set STILLS=10,32,44,58,67,80
"%BL%" -b --factory-startup -P spom3.py -- "%~dp0preview\stills3" 138 2584 > render_log_pom3_stills.txt 2>&1
set STILLS=
echo POMPEII P3 - STILLS DONE: preview\stills3 >> status-pompeii.txt

echo POMPEII P3 - render STARTED: frames 138..2583 to renders\POV_Pompeii_Part3_v1_raw.mp4 >> status-pompeii.txt
echo POMPEII P3 - rendering video (long - leave it running)... > status.txt
set MP4=POV_Pompeii_Part3_v1_raw.mp4
"%BL%" -b --factory-startup -P spom3.py -- "%~dp0renders" 138 2584 > render_log_pom3.txt 2>&1
set MP4=
if exist "%~dp0renders\POV_Pompeii_Part3_v1_raw.mp4" if exist "%~dp0renders\POV_Pompeii_Part3_v1_raw.mp4.done" (
  for %%F in ("%~dp0renders\POV_Pompeii_Part3_v1_raw.mp4") do echo POMPEII P3 - DONE: renders\POV_Pompeii_Part3_v1_raw.mp4 frames=2446 bytes=%%~zF >> status-pompeii.txt
  echo POMPEII P3 - DONE: renders\POV_Pompeii_Part3_v1_raw.mp4 >> status.txt
) else (
  echo POMPEII P3 - render FAILED - see render_log_pom3.txt >> status-pompeii.txt
  echo POMPEII P3 - render FAILED - see render_log_pom3.txt >> status.txt
)
