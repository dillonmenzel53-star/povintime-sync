@echo off
REM ============================================================
REM  DEFECTOR PART 1 - collision check + test stills
REM  Renders into the FRESH folders stills-nk1 / check-nk1:
REM  the scene script skips any frame whose PNG already exists
REM  in the output folder, so a fresh folder is mandatory.
REM  Files must sit in the Pompeii_RTX_pack folder root, next to
REM  pombase.py:  snk1.py, pnk1lines.json, pnk1warp.json
REM ============================================================
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo DEFECTOR P1 - FAILED: Blender 5.1 not found in Program Files > status.txt
  exit /b 1
)
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=64

echo DEFECTOR P1 - step 1/2: collision check... > status.txt
set CHECK=1
"%BL%" -b --factory-startup -P snk1.py -- "%~dp0check-nk1" 0 1866 5 > check-log-nk1.txt 2>&1
set CHECK=
findstr /C:"0 problems" check-log-nk1.txt >nul
if errorlevel 1 (
  echo DEFECTOR P1 - FAILED at collision check - see check-log-nk1.txt >> status.txt
  exit /b 1
)
echo DEFECTOR P1 - collision check passed, step 2/2: test stills... >> status.txt
"%BL%" -b --factory-startup -P snk1.py -- "%~dp0stills-nk1" 127 128 > stills-log-nk1.txt 2>&1
"%BL%" -b --factory-startup -P snk1.py -- "%~dp0stills-nk1" 281 282 >> stills-log-nk1.txt 2>&1
"%BL%" -b --factory-startup -P snk1.py -- "%~dp0stills-nk1" 722 723 >> stills-log-nk1.txt 2>&1
"%BL%" -b --factory-startup -P snk1.py -- "%~dp0stills-nk1" 1118 1119 >> stills-log-nk1.txt 2>&1
"%BL%" -b --factory-startup -P snk1.py -- "%~dp0stills-nk1" 1608 1609 >> stills-log-nk1.txt 2>&1
"%BL%" -b --factory-startup -P snk1.py -- "%~dp0stills-nk1" 1835 1836 >> stills-log-nk1.txt 2>&1
echo DEFECTOR P1 - STILLS DONE: stills-nk1 folder >> status.txt
