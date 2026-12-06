@echo off
REM ============================================================
REM  HARAMBE PART 1 - handoff-pack build (staged 2026-12-05,
REM  fires only on Dillon's approval tap via the sync watcher).
REM  Part 1 renders ALONE first (pack rule). Files live in the
REM  harambe\ subfolder; pack-root files are NOT touched.
REM  Step 0: folders + wait for sync. Step 1: reassemble chunked
REM  textures (copy /b) + decode textures.
REM  Step 2: collision gate (WORKBENCH) - must print 0 problems.
REM  Step 3: EEVEE test stills into FRESH preview1 folder.
REM  Step 4: render -> harambe\renders\POV_Harambe_Part1_raw.mp4
REM ============================================================
setlocal
cd /d "%~dp0"
set "HP=%~dp0harambe"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo HARAMBE - FAILED: Blender 5.1 not found in Program Files > status-harambe.txt
  echo HARAMBE - FAILED: Blender not found - see status-harambe.txt > status.txt
  exit /b 1
)
if not exist "%HP%" mkdir "%HP%"
if not exist "%HP%\renders" mkdir "%HP%\renders"
if not exist "%HP%\tex" mkdir "%HP%\tex"
if not exist "%HP%\preview1" mkdir "%HP%\preview1"
echo HARAMBE - step 0/4: waiting for files to sync... > status-harambe.txt
echo HARAMBE - step 0/4: waiting for files to sync... > status.txt
set /a WAITN=0
:waitloop
if exist "%HP%\sharambe1.py" if exist "%HP%\hprops.py" if exist "%HP%\pombase.py" if exist "%HP%\chcore.py" if exist "%HP%\povworld.py" if exist "%HP%\hv1lines.json" if exist "%HP%\tex\ch_sky_day.png.b64.001" if exist "%HP%\tex\ch_sky_day.png.b64.002" if exist "%HP%\tex\h_sign.png.b64.001" if exist "%HP%\tex\h_sign.png.b64.013" goto filesready
set /a WAITN+=1
if %WAITN% GEQ 40 (
  echo HARAMBE - FAILED: files did not finish syncing - see sync-status.txt >> status-harambe.txt
  echo HARAMBE - FAILED: files did not finish syncing - see status-harambe.txt >> status.txt
  exit /b 1
)
timeout /t 15 /nobreak >nul 2>&1
goto waitloop
:filesready
echo HARAMBE - reassembling chunked textures... >> status-harambe.txt
for %%F in ("%HP%\tex\*.b64.001") do copy /b "%%~dpnF.*" "%%~dpnF" >nul 2>&1
echo HARAMBE - decoding textures... >> status-harambe.txt
for %%F in ("%HP%\tex\*.b64") do certutil -f -decode "%%F" "%%~dpnF" >nul 2>&1
if not exist "%HP%\tex\ch_sky_day.png" (
  echo HARAMBE - FAILED: texture decode - see status-harambe.txt >> status.txt
  echo HARAMBE - FAILED: texture decode >> status-harambe.txt
  exit /b 1
)
if not exist "%HP%\tex\h_sign.png" (
  echo HARAMBE - FAILED: texture decode sign - see status-harambe.txt >> status.txt
  echo HARAMBE - FAILED: texture decode sign >> status-harambe.txt
  exit /b 1
)
echo HARAMBE - files synced, textures decoded >> status-harambe.txt
echo HARAMBE - step 2/4: collision gate Part 1... >> status-harambe.txt
echo HARAMBE - step 2/4: collision gate Part 1... > status.txt
set ENGINE=WORKBENCH
set CHECK=1
set NPCCHECK=1
"%BL%" -b --factory-startup -P "%HP%\sharambe1.py" -- "%HP%\check1" 0 2160 2 > "%HP%\check-log-harambe1.txt" 2>&1
findstr /C:"0 problems" "%HP%\check-log-harambe1.txt" >nul
if errorlevel 1 (
  echo HARAMBE - FAILED: Part 1 collision gate - see harambe\check-log-harambe1.txt >> status-harambe.txt
  echo HARAMBE - FAILED: Part 1 collision gate - see status-harambe.txt >> status.txt
  exit /b 1
)
set CHECK=
set NPCCHECK=
for /f "delims=" %%L in ('findstr /C:"COLLISION_CHECK" "%HP%\check-log-harambe1.txt"') do echo HARAMBE - gate P1 passed: %%L >> status-harambe.txt
echo HARAMBE - step 3/4: EEVEE test stills Part 1... >> status-harambe.txt
echo HARAMBE - step 3/4: EEVEE test stills Part 1... > status.txt
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=16
rmdir /s /q "%HP%\preview1" 2>nul & mkdir "%HP%\preview1"
set STILLS=1.5,6.0,17.0,25.0,38.0,51.0,58.0,65.0,70.0
"%BL%" -b --factory-startup -P "%HP%\sharambe1.py" -- "%HP%\preview1" 0 2160 > "%HP%\stills-log-harambe1.txt" 2>&1
set STILLS=
set /a NS1=0 & for %%F in ("%HP%\preview1\f_*.png") do set /a NS1+=1
if %NS1% EQU 0 (
  echo HARAMBE - FAILED: Part 1 stills produced no frames - see harambe\stills-log-harambe1.txt >> status-harambe.txt
  echo HARAMBE - FAILED: stills P1 - see status-harambe.txt >> status.txt
  exit /b 1
)
echo HARAMBE - stills done: P1=%NS1% frames >> status-harambe.txt
echo HARAMBE - step 4/4: render P1 STARTED: frames 0..2159 to harambe\renders\POV_Harambe_Part1_raw.mp4 >> status-harambe.txt
echo HARAMBE - step 4/4: rendering Part 1 (long - leave it running)... > status.txt
set MP4=POV_Harambe_Part1_raw.mp4
"%BL%" -b --factory-startup -P "%HP%\sharambe1.py" -- "%HP%\renders" 0 2160 > "%HP%\render_log_harambe1.txt" 2>&1
set MP4=
if exist "%HP%\renders\POV_Harambe_Part1_raw.mp4" if exist "%HP%\renders\POV_Harambe_Part1_raw.mp4.done" (
  for %%F in ("%HP%\renders\POV_Harambe_Part1_raw.mp4") do echo HARAMBE - P1 DONE: raw rendered, bytes=%%~zF >> status-harambe.txt
  echo HARAMBE - P1 DONE: raw in harambe\renders - see status-harambe.txt > status.txt
) else (
  echo HARAMBE - FAILED: render P1 - see harambe\render_log_harambe1.txt >> status-harambe.txt
  echo HARAMBE - FAILED: render P1 - see status-harambe.txt >> status.txt
  exit /b 1
)
