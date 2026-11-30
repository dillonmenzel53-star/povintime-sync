@echo off
REM ============================================================
REM  TITANIC PART 3 (FINALE) - collision check + test stills V2
REM  Same job as RUN-P3-STILLS.bat but renders into the FRESH
REM  folders stills-p3-v2 / check-p3-v2: the scene script skips
REM  any frame whose PNG already exists in the output folder,
REM  so re-running into stills-p3 silently kept the old stills.
REM  Files must sit in the Pompeii_RTX_pack folder root, next to
REM  pombase.py:  stitanic3.py, ptit3lines.json, ptit3warp.json
REM ============================================================
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo TITANIC P3 FINALE - FAILED: Blender 5.1 not found in Program Files > status.txt
  exit /b 1
)
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=64

echo TITANIC P3 FINALE - step 1/2: collision check... > status.txt
set CHECK=1
"%BL%" -b --factory-startup -P stitanic3.py -- "%~dp0check-p3-v2" 0 2123 5 > check-log-p3-v2.txt 2>&1
set CHECK=
findstr /C:"0 problems" check-log-p3-v2.txt >nul
if errorlevel 1 (
  echo TITANIC P3 FINALE - FAILED at collision check - see check-log-p3-v2.txt >> status.txt
  exit /b 1
)
echo TITANIC P3 FINALE - collision check passed, step 2/2: test stills... >> status.txt
"%BL%" -b --factory-startup -P stitanic3.py -- "%~dp0stills-p3-v2" 220 221 > stills-log-p3-v2.txt 2>&1
"%BL%" -b --factory-startup -P stitanic3.py -- "%~dp0stills-p3-v2" 595 596 >> stills-log-p3-v2.txt 2>&1
"%BL%" -b --factory-startup -P stitanic3.py -- "%~dp0stills-p3-v2" 1009 1010 >> stills-log-p3-v2.txt 2>&1
"%BL%" -b --factory-startup -P stitanic3.py -- "%~dp0stills-p3-v2" 1437 1438 >> stills-log-p3-v2.txt 2>&1
"%BL%" -b --factory-startup -P stitanic3.py -- "%~dp0stills-p3-v2" 1787 1788 >> stills-log-p3-v2.txt 2>&1
"%BL%" -b --factory-startup -P stitanic3.py -- "%~dp0stills-p3-v2" 2003 2004 >> stills-log-p3-v2.txt 2>&1
echo TITANIC P3 FINALE - STILLS DONE: stills-p3-v2 folder >> status.txt
