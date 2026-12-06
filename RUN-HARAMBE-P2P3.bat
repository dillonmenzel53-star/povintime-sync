@echo off
REM ============================================================
REM  HARAMBE PARTS 2+3 - runs ONLY after Part 1 is DONE in
REM  (textures arrive chunked; this bat reassembles + decodes
REM  them itself so it never depends on Part 1 leftovers.)
REM  status-harambe.txt (pack rule: Part 1 finished first).
REM  Gates Parts 2+3, EEVEE stills into preview2/preview3,
REM  then renders back-to-back ->
REM  harambe\renders\POV_Harambe_Part2_raw.mp4 / Part3_raw.mp4
REM ============================================================
setlocal
cd /d "%~dp0"
set "HP=%~dp0harambe"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo HARAMBE23 - FAILED: Blender 5.1 not found >> status-harambe.txt
  exit /b 1
)
findstr /C:"P1 DONE" "%~dp0status-harambe.txt" >nul
if errorlevel 1 (
  echo HARAMBE23 - BLOCKED: Part 1 is not DONE yet - run RUN-HARAMBE-P1.bat first >> status-harambe.txt
  echo HARAMBE23 - BLOCKED: Part 1 not DONE - see status-harambe.txt > status.txt
  exit /b 1
)
if not exist "%HP%\preview2" mkdir "%HP%\preview2"
if not exist "%HP%\preview3" mkdir "%HP%\preview3"
echo HARAMBE23 - waiting for files to sync... >> status-harambe.txt
set /a WAITN=0
:waitloop23
if exist "%HP%\sharambe2.py" if exist "%HP%\sharambe3.py" if exist "%HP%\hv2lines.json" if exist "%HP%\hv3lines.json" if exist "%HP%\tex\ch_sky_day.png.b64.001" if exist "%HP%\tex\ch_sky_day.png.b64.002" if exist "%HP%\tex\h_sign.png.b64.001" if exist "%HP%\tex\h_sign.png.b64.013" goto filesready23
set /a WAITN+=1
if %WAITN% GEQ 40 (
  echo HARAMBE23 - FAILED: files did not finish syncing - see sync-status.txt >> status-harambe.txt
  echo HARAMBE23 - FAILED: files did not finish syncing - see status-harambe.txt >> status.txt
  exit /b 1
)
timeout /t 15 /nobreak >nul 2>&1
goto waitloop23
:filesready23
echo HARAMBE23 - reassembling chunked textures... >> status-harambe.txt
for %%F in ("%HP%\tex\*.b64.001") do copy /b "%%~dpnF.*" "%%~dpnF" >nul 2>&1
echo HARAMBE23 - decoding textures... >> status-harambe.txt
for %%F in ("%HP%\tex\*.b64") do certutil -f -decode "%%F" "%%~dpnF" >nul 2>&1
if not exist "%HP%\tex\h_sign.png" (
  echo HARAMBE23 - FAILED: texture decode sign - see status-harambe.txt >> status.txt
  echo HARAMBE23 - FAILED: texture decode sign >> status-harambe.txt
  exit /b 1
)
echo HARAMBE23 - gates Parts 2+3... >> status-harambe.txt
echo HARAMBE23 - gates Parts 2+3... > status.txt
set ENGINE=WORKBENCH
set CHECK=1
set NPCCHECK=1
"%BL%" -b --factory-startup -P "%HP%\sharambe2.py" -- "%HP%\check2" 0 2160 2 > "%HP%\check-log-harambe2.txt" 2>&1
findstr /C:"0 problems" "%HP%\check-log-harambe2.txt" >nul
if errorlevel 1 (
  echo HARAMBE23 - FAILED: Part 2 collision gate - see harambe\check-log-harambe2.txt >> status-harambe.txt
  echo HARAMBE23 - FAILED: Part 2 gate - see status-harambe.txt >> status.txt
  exit /b 1
)
"%BL%" -b --factory-startup -P "%HP%\sharambe3.py" -- "%HP%\check3" 0 2580 2 > "%HP%\check-log-harambe3.txt" 2>&1
findstr /C:"0 problems" "%HP%\check-log-harambe3.txt" >nul
if errorlevel 1 (
  echo HARAMBE23 - FAILED: Part 3 collision gate - see harambe\check-log-harambe3.txt >> status-harambe.txt
  echo HARAMBE23 - FAILED: Part 3 gate - see status-harambe.txt >> status.txt
  exit /b 1
)
set CHECK=
set NPCCHECK=
for /f "delims=" %%L in ('findstr /C:"COLLISION_CHECK" "%HP%\check-log-harambe2.txt"') do echo HARAMBE23 - gate P2 passed: %%L >> status-harambe.txt
for /f "delims=" %%L in ('findstr /C:"COLLISION_CHECK" "%HP%\check-log-harambe3.txt"') do echo HARAMBE23 - gate P3 passed: %%L >> status-harambe.txt
echo HARAMBE23 - EEVEE test stills Parts 2+3... >> status-harambe.txt
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=16
rmdir /s /q "%HP%\preview2" 2>nul & mkdir "%HP%\preview2"
set STILLS=1.5,7.0,20.0,34.0,43.0,52.0,60.0,70.5
"%BL%" -b --factory-startup -P "%HP%\sharambe2.py" -- "%HP%\preview2" 0 2160 > "%HP%\stills-log-harambe2.txt" 2>&1
rmdir /s /q "%HP%\preview3" 2>nul & mkdir "%HP%\preview3"
set STILLS=1.5,7.0,20.0,33.0,49.0,64.0,74.0,82.0
"%BL%" -b --factory-startup -P "%HP%\sharambe3.py" -- "%HP%\preview3" 0 2580 > "%HP%\stills-log-harambe3.txt" 2>&1
set STILLS=
set /a NS2=0 & for %%F in ("%HP%\preview2\f_*.png") do set /a NS2+=1
set /a NS3=0 & for %%F in ("%HP%\preview3\f_*.png") do set /a NS3+=1
if %NS2% EQU 0 (
  echo HARAMBE23 - FAILED: Part 2 stills produced no frames >> status-harambe.txt
  exit /b 1
)
if %NS3% EQU 0 (
  echo HARAMBE23 - FAILED: Part 3 stills produced no frames >> status-harambe.txt
  exit /b 1
)
echo HARAMBE23 - stills done: P2=%NS2% P3=%NS3% frames >> status-harambe.txt
echo HARAMBE23 - render P2 STARTED: frames 0..2159 >> status-harambe.txt
echo HARAMBE23 - rendering Part 2 (long - leave it running)... > status.txt
set MP4=POV_Harambe_Part2_raw.mp4
"%BL%" -b --factory-startup -P "%HP%\sharambe2.py" -- "%HP%\renders" 0 2160 > "%HP%\render_log_harambe2.txt" 2>&1
set MP4=
if not exist "%HP%\renders\POV_Harambe_Part2_raw.mp4.done" (
  echo HARAMBE23 - FAILED: render P2 - see harambe\render_log_harambe2.txt >> status-harambe.txt
  echo HARAMBE23 - FAILED: render P2 - see status-harambe.txt >> status.txt
  exit /b 1
)
for %%F in ("%HP%\renders\POV_Harambe_Part2_raw.mp4") do echo HARAMBE23 - P2 render DONE: bytes=%%~zF >> status-harambe.txt
echo HARAMBE23 - render P3 STARTED: frames 0..2579 >> status-harambe.txt
echo HARAMBE23 - rendering Part 3 (long - leave it running)... > status.txt
set MP4=POV_Harambe_Part3_raw.mp4
"%BL%" -b --factory-startup -P "%HP%\sharambe3.py" -- "%HP%\renders" 0 2580 > "%HP%\render_log_harambe3.txt" 2>&1
set MP4=
if exist "%HP%\renders\POV_Harambe_Part3_raw.mp4" if exist "%HP%\renders\POV_Harambe_Part3_raw.mp4.done" (
  for %%F in ("%HP%\renders\POV_Harambe_Part3_raw.mp4") do echo HARAMBE23 - DONE: all 3 raws in harambe\renders - P3 bytes=%%~zF >> status-harambe.txt
  echo HARAMBE23 - DONE: all 3 raws rendered - see status-harambe.txt > status.txt
) else (
  echo HARAMBE23 - FAILED: render P3 - see harambe\render_log_harambe3.txt >> status-harambe.txt
  echo HARAMBE23 - FAILED: render P3 - see status-harambe.txt >> status.txt
  exit /b 1
)
