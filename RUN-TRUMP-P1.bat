@echo off
REM ============================================================
REM  TRUMP RALLY PART 1 - handoff-pack build (staged 2026-12-07,
REM  fires only on Dillon's approval tap via the sync watcher).
REM  Part 1 renders ALONE first (pack rule). Files live in the
REM  trump\ subfolder; pack-root files are NOT touched.
REM  Step 0: folders + wait for sync. Step 1: reassemble chunked
REM  textures (copy /b) + decode textures.
REM  Step 2: collision gate (WORKBENCH) - must print 0 problems.
REM  Step 3: EEVEE test stills into FRESH preview1 folder.
REM  Step 4: render -> trump\renders\POV_Trump_Part1_raw.mp4
REM ============================================================
setlocal
cd /d "%~dp0"
set "HP=%~dp0trump"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo TRUMP - FAILED: Blender 5.1 not found in Program Files > status-trump.txt
  echo TRUMP - FAILED: Blender not found - see status-trump.txt > status.txt
  exit /b 1
)
if not exist "%HP%" mkdir "%HP%"
if not exist "%HP%\renders" mkdir "%HP%\renders"
if not exist "%HP%\tex" mkdir "%HP%\tex"
if not exist "%HP%\preview1" mkdir "%HP%\preview1"
echo TRUMP - step 0/4: waiting for files to sync... > status-trump.txt
echo TRUMP - step 0/4: waiting for files to sync... > status.txt
set /a WAITN=0
:waitloop
if exist "%HP%\strump1.py" if exist "%HP%\tprops.py" if exist "%HP%\pombase.py" if exist "%HP%\chcore.py" if exist "%HP%\povworld.py" if exist "%HP%\tv1lines.json" if exist "%HP%\tex\ch_sky_day.png.b64.002" if exist "%HP%\tex\nat_grass.png.b64.004" if exist "%HP%\tex\l_asphalt.png.b64.002" if exist "%HP%\tex\t_chart.png.b64" goto filesready
set /a WAITN+=1
if %WAITN% GEQ 40 (
  echo TRUMP - FAILED: files did not finish syncing - see sync-status.txt >> status-trump.txt
  echo TRUMP - FAILED: files did not finish syncing - see status-trump.txt >> status.txt
  exit /b 1
)
timeout /t 15 /nobreak >nul 2>&1
goto waitloop
:filesready
echo TRUMP - reassembling chunked textures... >> status-trump.txt
for %%F in ("%HP%\tex\*.b64.001") do copy /b "%%~dpnF.*" "%%~dpnF" >nul 2>&1
echo TRUMP - decoding textures... >> status-trump.txt
for %%F in ("%HP%\tex\*.b64") do certutil -f -decode "%%F" "%%~dpnF" >nul 2>&1
if not exist "%HP%\tex\ch_sky_day.png" (
  echo TRUMP - FAILED: texture decode - see status-trump.txt >> status.txt
  echo TRUMP - FAILED: texture decode >> status-trump.txt
  exit /b 1
)
if not exist "%HP%\tex\t_chart.png" (
  echo TRUMP - FAILED: texture decode chart - see status-trump.txt >> status.txt
  echo TRUMP - FAILED: texture decode chart >> status-trump.txt
  exit /b 1
)
echo TRUMP - files synced, textures decoded >> status-trump.txt
echo TRUMP - step 2/4: collision gate Part 1... >> status-trump.txt
echo TRUMP - step 2/4: collision gate Part 1... > status.txt
set ENGINE=WORKBENCH
set CHECK=1
set NPCCHECK=1
"%BL%" -b --factory-startup -P "%HP%\strump1.py" -- "%HP%\check1" 0 1800 2 > "%HP%\check-log-trump1.txt" 2>&1
findstr /C:"0 problems" "%HP%\check-log-trump1.txt" >nul
if errorlevel 1 (
  echo TRUMP - FAILED: Part 1 collision gate - see trump\check-log-trump1.txt >> status-trump.txt
  echo TRUMP - FAILED: Part 1 collision gate - see status-trump.txt >> status.txt
  exit /b 1
)
set CHECK=
set NPCCHECK=
for /f "delims=" %%L in ('findstr /C:"COLLISION_CHECK" "%HP%\check-log-trump1.txt"') do echo TRUMP - gate P1 passed: %%L >> status-trump.txt
echo TRUMP - step 3/4: EEVEE test stills Part 1... >> status-trump.txt
echo TRUMP - step 3/4: EEVEE test stills Part 1... > status.txt
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=8
rmdir /s /q "%HP%\preview1" 2>nul & mkdir "%HP%\preview1"
set STILLS=1.5,6.0,15.0,24.0,29.0,36.0,47.0,54.0
"%BL%" -b --factory-startup -P "%HP%\strump1.py" -- "%HP%\preview1" 0 1800 > "%HP%\stills-log-trump1.txt" 2>&1
set STILLS=
set /a NS1=0 & for %%F in ("%HP%\preview1\f_*.png") do set /a NS1+=1
if %NS1% EQU 0 (
  echo TRUMP - FAILED: Part 1 stills produced no frames - see trump\stills-log-trump1.txt >> status-trump.txt
  echo TRUMP - FAILED: stills P1 - see status-trump.txt >> status.txt
  exit /b 1
)
echo TRUMP - stills done: P1=%NS1% frames >> status-trump.txt
echo TRUMP - step 4/4: render P1 STARTED: frames 0..1799 to trump\renders\POV_Trump_Part1_raw.mp4 >> status-trump.txt
echo TRUMP - step 4/4: rendering Part 1 (long - leave it running)... > status.txt
set MP4=POV_Trump_Part1_raw.mp4
"%BL%" -b --factory-startup -P "%HP%\strump1.py" -- "%HP%\renders" 0 1800 > "%HP%\render_log_trump1.txt" 2>&1
set MP4=
if exist "%HP%\renders\POV_Trump_Part1_raw.mp4" if exist "%HP%\renders\POV_Trump_Part1_raw.mp4.done" (
  for %%F in ("%HP%\renders\POV_Trump_Part1_raw.mp4") do echo TRUMP - P1 DONE: raw rendered, bytes=%%~zF >> status-trump.txt
  echo TRUMP - P1 DONE: raw in trump\renders - see status-trump.txt > status.txt
) else (
  echo TRUMP - FAILED: render P1 - see trump\render_log_trump1.txt >> status-trump.txt
  echo TRUMP - FAILED: render P1 - see status-trump.txt >> status.txt
  exit /b 1
)
