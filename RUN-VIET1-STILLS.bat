@echo off
REM ============================================================
REM  VIETNAM PART 1 - collision check + test stills
REM  Renders into the FRESH folder preview\stills-viet1:
REM  the scene script skips any frame whose PNG already exists
REM  in the output folder, so a fresh folder is mandatory.
REM  Files must sit in the Pompeii_RTX_pack folder root, next to
REM  pombase.py / spom.py:  sviet1.py, pviet1lines.json,
REM  pviet1warp.json
REM  Stills: 6 story-time stills (10/24/40/51/63/71 s) via the
REM  script's STILLS env - firebase x2, trail, trap, ambush x2.
REM ============================================================
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo VIETNAM P1 - FAILED: Blender 5.1 not found in Program Files > status.txt
  exit /b 1
)
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=64

echo VIETNAM P1 - step 1/2: collision check... > status.txt
set CHECK=1
"%BL%" -b --factory-startup -P sviet1.py -- "%~dp0check-viet1" 138 1991 5 > check-log-viet1.txt 2>&1
set CHECK=
findstr /C:"0 problems" check-log-viet1.txt >nul
if errorlevel 1 (
  echo VIETNAM P1 - FAILED at collision check - see check-log-viet1.txt >> status.txt
  exit /b 1
)
echo VIETNAM P1 - collision check passed, step 2/2: test stills... >> status.txt
if not exist "%~dp0preview" mkdir "%~dp0preview"
if exist "%~dp0preview\stills-viet1" rmdir /s /q "%~dp0preview\stills-viet1"
mkdir "%~dp0preview\stills-viet1"
set STILLS=10,24,40,51,63,71
"%BL%" -b --factory-startup -P sviet1.py -- "%~dp0preview\stills-viet1" 138 1991 > stills-log-viet1.txt 2>&1
set STILLS=
echo VIETNAM P1 - STILLS DONE: preview\stills-viet1 folder >> status.txt
