@echo off
REM ============================================================
REM  CHERNOBYL PART 1 - new-style kit build (Dillon 2026-12-03:
REM  run without him after one approval tap).
REM  Kit lives in chernobyl\ subfolder (its pombase.py is a style
REM  fork - pack root files are NOT touched).
REM  Step 0: create subfolders + wait for the sync watcher to land
REM         the kit files (it cannot create folders itself).
REM  Step 1: collision gate (BUILD_GUIDE step 2) - a failed gate
REM         stops the run BEFORE any render starts.
REM  Step 2: 7 test stills via the kit stills bat (fresh preview).
REM  Step 3: full render 0..1487 ->
REM         chernobyl\renders\POV_Chernobyl_Part1_v1_raw.mp4
REM ============================================================
setlocal
cd /d "%~dp0"
set "CH=%~dp0chernobyl"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo CHERNOBYL P1 - FAILED: Blender 5.1 not found in Program Files > status-chernobyl.txt
  echo CHERNOBYL P1 - FAILED: Blender not found - see status-chernobyl.txt > status.txt
  exit /b 1
)
if not exist "%CH%" mkdir "%CH%"
if not exist "%CH%\renders" mkdir "%CH%\renders"
if not exist "%CH%\tex" mkdir "%CH%\tex"
if not exist "%CH%\vo" mkdir "%CH%\vo"
if not exist "%CH%\fonts" mkdir "%CH%\fonts"

echo CHERNOBYL P1 - step 0/3: waiting for kit files to sync... > status-chernobyl.txt
echo CHERNOBYL P1 - step 0/3: waiting for kit files to sync... > status.txt
set /a WAITN=0
:waitloop
if exist "%CH%\schern.py" if exist "%CH%\pombase.py" if exist "%CH%\pch1lines.json" if exist "%CH%\tex\ch_sky_day.png.b64" if exist "%CH%\tex\ch_sky_night.png.b64" if exist "%CH%\RUN-CHERNOBYL-STILLS.bat" goto filesready
set /a WAITN+=1
if %WAITN% GEQ 40 (
  echo CHERNOBYL P1 - FAILED: kit files did not finish syncing - see sync-status.txt >> status-chernobyl.txt
  echo CHERNOBYL P1 - FAILED: kit files did not finish syncing - see status-chernobyl.txt >> status.txt
  exit /b 1
)
timeout /t 15 /nobreak >nul 2>&1
goto waitloop
:filesready
echo CHERNOBYL P1 - decoding textures... >> status-chernobyl.txt
for %%F in ("%CH%\tex\*.b64") do certutil -f -decode "%%F" "%%~dpnF" >nul 2>&1
if not exist "%CH%\tex\ch_sky_day.png" (
  echo CHERNOBYL P1 - FAILED: texture decode - see status-chernobyl.txt >> status.txt
  echo CHERNOBYL P1 - FAILED: texture decode >> status-chernobyl.txt
  exit /b 1
)
echo CHERNOBYL P1 - kit files synced >> status-chernobyl.txt

echo CHERNOBYL P1 - step 1/3: collision check... >> status-chernobyl.txt
echo CHERNOBYL P1 - step 1/3: collision check... > status.txt
set CHECK=1
set ENGINE=WORKBENCH
"%BL%" -b --factory-startup -P "%CH%\schern.py" -- "%CH%\check-chernobyl" 0 1488 2 > "%CH%\check-log-chernobyl.txt" 2>&1
set CHECK=
findstr /C:"0 problems" "%CH%\check-log-chernobyl.txt" >nul
if errorlevel 1 (
  echo CHERNOBYL P1 - FAILED: collision check - see chernobyl\check-log-chernobyl.txt >> status-chernobyl.txt
  echo CHERNOBYL P1 - FAILED: collision check - see status-chernobyl.txt >> status.txt
  exit /b 1
)
for /f "delims=" %%L in ('findstr /C:"COLLISION_CHECK" "%CH%\check-log-chernobyl.txt"') do echo CHERNOBYL P1 - gate passed: %%L >> status-chernobyl.txt

echo CHERNOBYL P1 - step 2/3: test stills... >> status-chernobyl.txt
echo CHERNOBYL P1 - step 2/3: test stills... > status.txt
if exist "%CH%\preview" (
  if exist "%CH%\preview-prev" rmdir /s /q "%CH%\preview-prev"
  move "%CH%\preview" "%CH%\preview-prev" >nul
)
call "%CH%\RUN-CHERNOBYL-STILLS.bat"
set /a NSTILL=0
for %%F in ("%CH%\preview\f_*.png") do set /a NSTILL+=1
if %NSTILL% EQU 0 (
  echo CHERNOBYL P1 - FAILED: stills produced no frames - see chernobyl\stills_log.txt >> status-chernobyl.txt
  echo CHERNOBYL P1 - FAILED: stills - see status-chernobyl.txt >> status.txt
  exit /b 1
)
echo CHERNOBYL P1 - stills done: %NSTILL% frames in chernobyl\preview >> status-chernobyl.txt

echo CHERNOBYL P1 - step 3/3: render STARTED: frames 0..1487 to chernobyl\renders\POV_Chernobyl_Part1_v1_raw.mp4 >> status-chernobyl.txt
echo CHERNOBYL P1 - step 3/3: rendering (long - leave it running)... > status.txt
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=48
set MP4=POV_Chernobyl_Part1_v1_raw.mp4
"%BL%" -b --factory-startup -P "%CH%\schern.py" -- "%CH%\renders" 0 1488 > "%CH%\render_log_chernobyl.txt" 2>&1
set MP4=
if exist "%CH%\renders\POV_Chernobyl_Part1_v1_raw.mp4" if exist "%CH%\renders\POV_Chernobyl_Part1_v1_raw.mp4.done" (
  for %%F in ("%CH%\renders\POV_Chernobyl_Part1_v1_raw.mp4") do echo CHERNOBYL P1 - DONE: chernobyl\renders\POV_Chernobyl_Part1_v1_raw.mp4 frames=1488 bytes=%%~zF >> status-chernobyl.txt
  echo CHERNOBYL P1 - DONE: chernobyl\renders\POV_Chernobyl_Part1_v1_raw.mp4 >> status.txt
) else (
  echo CHERNOBYL P1 - FAILED: render - see chernobyl\render_log_chernobyl.txt >> status-chernobyl.txt
  echo CHERNOBYL P1 - FAILED: render - see status-chernobyl.txt >> status.txt
  exit /b 1
)
