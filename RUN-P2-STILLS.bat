@echo off
REM ============================================================
REM  TITANIC PART 2 (FIXED) - collision check + test stills
REM  Run this file. Nothing to type.
REM  Files must sit in the Pompeii_RTX_pack folder root, next to
REM  pombase.py:  stitanic2.py, ptit2lines.json, ptit2warp.json
REM  Output folders are ABSOLUTE (%~dp0...) so the stills land
REM  in this folder's check-p2 / stills-p2 every time.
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

echo TITANIC P2 FIXED - step 1/2: collision check... > status.txt
set CHECK=1
"%BL%" -b --factory-startup -P stitanic2.py -- "%~dp0check-p2" 0 1898 5 > check-log-p2.txt 2>&1
set CHECK=
findstr /C:"0 problems" check-log-p2.txt >nul
if errorlevel 1 (
  echo TITANIC P2 FIXED - FAILED at collision check - see check-log-p2.txt >> status.txt
  echo Collision check FAILED. See check-log-p2.txt - tell Muse.
  pause
  exit /b 1
)
echo TITANIC P2 FIXED - collision check passed, step 2/2: test stills... >> status.txt
"%BL%" -b --factory-startup -P stitanic2.py -- "%~dp0stills-p2" 60 61 > stills-log-p2.txt 2>&1
"%BL%" -b --factory-startup -P stitanic2.py -- "%~dp0stills-p2" 255 256 >> stills-log-p2.txt 2>&1
"%BL%" -b --factory-startup -P stitanic2.py -- "%~dp0stills-p2" 630 631 >> stills-log-p2.txt 2>&1
"%BL%" -b --factory-startup -P stitanic2.py -- "%~dp0stills-p2" 1230 1231 >> stills-log-p2.txt 2>&1
"%BL%" -b --factory-startup -P stitanic2.py -- "%~dp0stills-p2" 1470 1471 >> stills-log-p2.txt 2>&1
"%BL%" -b --factory-startup -P stitanic2.py -- "%~dp0stills-p2" 1650 1651 >> stills-log-p2.txt 2>&1
echo TITANIC P2 FIXED - STILLS DONE: stills-p2 folder >> status.txt
echo DONE. The test stills are in the stills-p2 folder.
pause
