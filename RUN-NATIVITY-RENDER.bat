@echo off
REM ============================================================
REM  THE FIRST CHRISTMAS TRILOGY - new-style kit build (Dillon
REM  2026-12-03: staged only - fires on his approval tap).
REM  Files live in nativity\ subfolder (kit pombase fork shared
REM  by all three parts - pack root files are NOT touched).
REM  Step 0: create subfolders + wait for the sync watcher to
REM         land the files (it cannot create folders itself).
REM  Step 1: collision gates x3 (WORKBENCH) - any failed gate
REM         stops the run BEFORE any render starts.
REM  Step 2: EEVEE test stills into FRESH preview1/2/3 folders.
REM  Step 3: renders back-to-back ->
REM         nativity\renders\POV_Nativity_PartN_v1_raw.mp4
REM ============================================================
setlocal
cd /d "%~dp0"
set "NP=%~dp0nativity"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo NATIVITY - FAILED: Blender 5.1 not found in Program Files > status-nativity.txt
  echo NATIVITY - FAILED: Blender not found - see status-nativity.txt > status.txt
  exit /b 1
)
if not exist "%NP%" mkdir "%NP%"
if not exist "%NP%\renders" mkdir "%NP%\renders"
if not exist "%NP%\tex" mkdir "%NP%\tex"
if not exist "%NP%\preview1" mkdir "%NP%\preview1"
if not exist "%NP%\preview2" mkdir "%NP%\preview2"
if not exist "%NP%\preview3" mkdir "%NP%\preview3"

echo NATIVITY - step 0/3: waiting for files to sync... > status-nativity.txt
echo NATIVITY - step 0/3: waiting for files to sync... > status.txt
set /a WAITN=0
:waitloop
if exist "%NP%\snat1.py" if exist "%NP%\snat2.py" if exist "%NP%\snat3.py" if exist "%NP%\pombase.py" if exist "%NP%\pnat1lines.json" if exist "%NP%\pnat2lines.json" if exist "%NP%\pnat3lines.json" if exist "%NP%\tex\nt_stone.png.b64" if exist "%NP%\tex\np_sky_dawn.png.b64" goto filesready
set /a WAITN+=1
if %WAITN% GEQ 40 (
  echo NATIVITY - FAILED: files did not finish syncing - see sync-status.txt >> status-nativity.txt
  echo NATIVITY - FAILED: files did not finish syncing - see status-nativity.txt >> status.txt
  exit /b 1
)
timeout /t 15 /nobreak >nul 2>&1
goto waitloop
:filesready
echo NATIVITY - decoding textures... >> status-nativity.txt
for %%F in ("%NP%\tex\*.b64") do certutil -f -decode "%%F" "%%~dpnF" >nul 2>&1
if not exist "%NP%\tex\nt_stone.png" (
  echo NATIVITY - FAILED: texture decode - see status-nativity.txt >> status.txt
  echo NATIVITY - FAILED: texture decode >> status-nativity.txt
  exit /b 1
)
if not exist "%NP%\tex\np_sky_dawn.png" (
  echo NATIVITY - FAILED: texture decode dawn sky - see status-nativity.txt >> status.txt
  echo NATIVITY - FAILED: texture decode dawn sky >> status-nativity.txt
  exit /b 1
)
echo NATIVITY - files synced, textures decoded >> status-nativity.txt

echo NATIVITY - step 1/3: collision gates x3... >> status-nativity.txt
echo NATIVITY - step 1/3: collision gates x3... > status.txt
set ENGINE=WORKBENCH
set CHECK=1
"%BL%" -b --factory-startup -P "%NP%\snat1.py" -- "%NP%\check1" 0 1860 2 > "%NP%\check-log-nativity1.txt" 2>&1
findstr /C:"0 problems" "%NP%\check-log-nativity1.txt" >nul
if errorlevel 1 (
  echo NATIVITY - FAILED: Part 1 collision gate - see nativity\check-log-nativity1.txt >> status-nativity.txt
  echo NATIVITY - FAILED: Part 1 collision gate - see status-nativity.txt >> status.txt
  exit /b 1
)
"%BL%" -b --factory-startup -P "%NP%\snat2.py" -- "%NP%\check2" 0 1980 2 > "%NP%\check-log-nativity2.txt" 2>&1
findstr /C:"0 problems" "%NP%\check-log-nativity2.txt" >nul
if errorlevel 1 (
  echo NATIVITY - FAILED: Part 2 collision gate - see nativity\check-log-nativity2.txt >> status-nativity.txt
  echo NATIVITY - FAILED: Part 2 collision gate - see status-nativity.txt >> status.txt
  exit /b 1
)
"%BL%" -b --factory-startup -P "%NP%\snat3.py" -- "%NP%\check3" 0 2460 2 > "%NP%\check-log-nativity3.txt" 2>&1
findstr /C:"0 problems" "%NP%\check-log-nativity3.txt" >nul
if errorlevel 1 (
  echo NATIVITY - FAILED: Part 3 collision gate - see nativity\check-log-nativity3.txt >> status-nativity.txt
  echo NATIVITY - FAILED: Part 3 collision gate - see status-nativity.txt >> status.txt
  exit /b 1
)
set CHECK=
for /f "delims=" %%L in ('findstr /C:"COLLISION_CHECK" "%NP%\check-log-nativity1.txt"') do echo NATIVITY - gate P1 passed: %%L >> status-nativity.txt
for /f "delims=" %%L in ('findstr /C:"COLLISION_CHECK" "%NP%\check-log-nativity2.txt"') do echo NATIVITY - gate P2 passed: %%L >> status-nativity.txt
for /f "delims=" %%L in ('findstr /C:"COLLISION_CHECK" "%NP%\check-log-nativity3.txt"') do echo NATIVITY - gate P3 passed: %%L >> status-nativity.txt

echo NATIVITY - step 2/3: EEVEE test stills... >> status-nativity.txt
echo NATIVITY - step 2/3: EEVEE test stills... > status.txt
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=32
rmdir /s /q "%NP%\preview1" 2>nul & mkdir "%NP%\preview1"
set STILLS=2.0,8.0,14.5,25.0,30.0,42.0,49.0,55.0,60.5
"%BL%" -b --factory-startup -P "%NP%\snat1.py" -- "%NP%\preview1" 0 1860 > "%NP%\stills-log-nativity1.txt" 2>&1
rmdir /s /q "%NP%\preview2" 2>nul & mkdir "%NP%\preview2"
set STILLS=2.0,8.5,15.0,22.0,29.0,35.0,44.0,52.0,57.0,63.0
"%BL%" -b --factory-startup -P "%NP%\snat2.py" -- "%NP%\preview2" 0 1980 > "%NP%\stills-log-nativity2.txt" 2>&1
rmdir /s /q "%NP%\preview3" 2>nul & mkdir "%NP%\preview3"
set STILLS=3.0,8.0,17.0,25.0,34.0,44.0,52.0,58.0,70.0,79.0
"%BL%" -b --factory-startup -P "%NP%\snat3.py" -- "%NP%\preview3" 0 2460 > "%NP%\stills-log-nativity3.txt" 2>&1
set STILLS=
set /a NS1=0 & for %%F in ("%NP%\preview1\f_*.png") do set /a NS1+=1
set /a NS2=0 & for %%F in ("%NP%\preview2\f_*.png") do set /a NS2+=1
set /a NS3=0 & for %%F in ("%NP%\preview3\f_*.png") do set /a NS3+=1
if %NS1% EQU 0 (
  echo NATIVITY - FAILED: Part 1 stills produced no frames - see nativity\stills-log-nativity1.txt >> status-nativity.txt
  echo NATIVITY - FAILED: stills P1 - see status-nativity.txt >> status.txt
  exit /b 1
)
if %NS2% EQU 0 (
  echo NATIVITY - FAILED: Part 2 stills produced no frames - see nativity\stills-log-nativity2.txt >> status-nativity.txt
  echo NATIVITY - FAILED: stills P2 - see status-nativity.txt >> status.txt
  exit /b 1
)
if %NS3% EQU 0 (
  echo NATIVITY - FAILED: Part 3 stills produced no frames - see nativity\stills-log-nativity3.txt >> status-nativity.txt
  echo NATIVITY - FAILED: stills P3 - see status-nativity.txt >> status.txt
  exit /b 1
)
echo NATIVITY - stills done: P1=%NS1% P2=%NS2% P3=%NS3% frames >> status-nativity.txt

echo NATIVITY - step 3/3: render P1 STARTED: frames 0..1859 to nativity\renders\POV_Nativity_Part1_v1_raw.mp4 >> status-nativity.txt
echo NATIVITY - step 3/3: rendering Part 1 of 3 (long - leave it running)... > status.txt
set SAMPLES=48
set MP4=POV_Nativity_Part1_v1_raw.mp4
"%BL%" -b --factory-startup -P "%NP%\snat1.py" -- "%NP%\renders" 0 1860 > "%NP%\render_log_nativity1.txt" 2>&1
set MP4=
if not exist "%NP%\renders\POV_Nativity_Part1_v1_raw.mp4.done" (
  echo NATIVITY - FAILED: render P1 - see nativity\render_log_nativity1.txt >> status-nativity.txt
  echo NATIVITY - FAILED: render P1 - see status-nativity.txt >> status.txt
  exit /b 1
)
for %%F in ("%NP%\renders\POV_Nativity_Part1_v1_raw.mp4") do echo NATIVITY - P1 render DONE: bytes=%%~zF >> status-nativity.txt

echo NATIVITY - step 3/3: render P2 STARTED: frames 0..1979 to nativity\renders\POV_Nativity_Part2_v1_raw.mp4 >> status-nativity.txt
echo NATIVITY - step 3/3: rendering Part 2 of 3 (long - leave it running)... > status.txt
set MP4=POV_Nativity_Part2_v1_raw.mp4
"%BL%" -b --factory-startup -P "%NP%\snat2.py" -- "%NP%\renders" 0 1980 > "%NP%\render_log_nativity2.txt" 2>&1
set MP4=
if not exist "%NP%\renders\POV_Nativity_Part2_v1_raw.mp4.done" (
  echo NATIVITY - FAILED: render P2 - see nativity\render_log_nativity2.txt >> status-nativity.txt
  echo NATIVITY - FAILED: render P2 - see status-nativity.txt >> status.txt
  exit /b 1
)
for %%F in ("%NP%\renders\POV_Nativity_Part2_v1_raw.mp4") do echo NATIVITY - P2 render DONE: bytes=%%~zF >> status-nativity.txt

echo NATIVITY - step 3/3: render P3 STARTED: frames 0..2459 to nativity\renders\POV_Nativity_Part3_v1_raw.mp4 >> status-nativity.txt
echo NATIVITY - step 3/3: rendering Part 3 of 3 (long - leave it running)... > status.txt
set MP4=POV_Nativity_Part3_v1_raw.mp4
"%BL%" -b --factory-startup -P "%NP%\snat3.py" -- "%NP%\renders" 0 2460 > "%NP%\render_log_nativity3.txt" 2>&1
set MP4=
if exist "%NP%\renders\POV_Nativity_Part3_v1_raw.mp4" if exist "%NP%\renders\POV_Nativity_Part3_v1_raw.mp4.done" (
  for %%F in ("%NP%\renders\POV_Nativity_Part3_v1_raw.mp4") do echo NATIVITY - DONE: all 3 raws in nativity\renders - P3 bytes=%%~zF >> status-nativity.txt
  echo NATIVITY - DONE: all 3 raws rendered - see status-nativity.txt > status.txt
) else (
  echo NATIVITY - FAILED: render P3 - see nativity\render_log_nativity3.txt >> status-nativity.txt
  echo NATIVITY - FAILED: render P3 - see status-nativity.txt >> status.txt
  exit /b 1
)
