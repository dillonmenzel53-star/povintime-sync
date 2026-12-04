@echo off
REM ============================================================
REM  THE FIRST CHRISTMAS TRILOGY - KIT v3 REBUILD (2026-12-03).
REM  World-layer rebuild fixing the four defects (frozen extras,
REM  blank buildings, no sense of place, ground ending at sky).
REM  Files live in nativity-v3\part1|part2|part3 (each part is
REM  self-contained: v3 pombase + patched chcore + povworld).
REM  Step 0: kill any stale blender (the flawed old-fork Part 2
REM         render may still be running), create subfolders,
REM         wait for the sync watcher to land the files.
REM  Step 1: collision gates x3 (WORKBENCH, CHECK=1 NPCCHECK=1)
REM         + route check - any failure stops before renders.
REM  Step 2: EEVEE test stills into FRESH preview1/2/3 folders.
REM  Step 3: renders back-to-back ->
REM         nativity-v3\renders\POV_Nativity_PartN_v3_raw.mp4
REM ============================================================
setlocal
cd /d "%~dp0"
set "NV=%~dp0nativity-v3"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo NATIVITY-V3 - FAILED: Blender 5.1 not found in Program Files > status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: Blender not found - see status-nativity-v3.txt > status.txt
  exit /b 1
)
echo NATIVITY-V3 - step 0/3: killing stale blender, waiting for files to sync... > status-nativity-v3.txt
taskkill /F /IM blender.exe >nul 2>&1
if not exist "%NV%" mkdir "%NV%"
if not exist "%NV%\renders" mkdir "%NV%\renders"
del /q "%NV%\renders\POV_Nativity_Part*_v3_raw.mp4" 2>nul
del /q "%NV%\renders\POV_Nativity_Part*_v3_raw.mp4.done" 2>nul
for %%P in (1 2 3) do (
  if not exist "%NV%\part%%P" mkdir "%NV%\part%%P"
  if not exist "%NV%\part%%P\tex" mkdir "%NV%\part%%P\tex"
  if not exist "%NV%\preview%%P" mkdir "%NV%\preview%%P"
)
set /a WAITN=0
:waitloop
if exist "%NV%\part1\snat1.py" if exist "%NV%\part2\snat2.py" if exist "%NV%\part3\snat3.py" if exist "%NV%\part1\povworld.py" if exist "%NV%\part1\tex\nat_grass.png.b64" if exist "%NV%\part3\tex\np_sky_dawn.png.b64" goto filesready
set /a WAITN+=1
if %WAITN% GEQ 40 (
  echo NATIVITY-V3 - FAILED: files did not finish syncing - see sync-status.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: files did not finish syncing - see status-nativity-v3.txt > status.txt
  exit /b 1
)
timeout /t 15 /nobreak >nul 2>&1
goto waitloop
:filesready
echo NATIVITY-V3 - decoding textures... >> status-nativity-v3.txt
for %%P in (1 2 3) do for %%F in ("%NV%\part%%P\tex\*.b64") do certutil -f -decode "%%F" "%%~dpnF" >nul 2>&1
if not exist "%NV%\part1\tex\nat_grass.png" (
  echo NATIVITY-V3 - FAILED: texture decode - see status-nativity-v3.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: texture decode - see status-nativity-v3.txt > status.txt
  exit /b 1
)
if not exist "%NV%\part3\tex\np_sky_dawn.png" (
  echo NATIVITY-V3 - FAILED: texture decode dawn sky - see status-nativity-v3.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: texture decode dawn sky - see status-nativity-v3.txt > status.txt
  exit /b 1
)
echo NATIVITY-V3 - files synced, textures decoded >> status-nativity-v3.txt

echo NATIVITY-V3 - step 1/3: collision gates x3 (CHECK + NPCCHECK + routes)... >> status-nativity-v3.txt
echo NATIVITY-V3 - step 1/3: collision gates x3... > status.txt
set ENGINE=WORKBENCH
set CHECK=1
set NPCCHECK=1
"%BL%" -b --factory-startup -P "%NV%\part1\snat1.py" -- "%NV%\part1\check" 0 1860 1 > "%NV%\check-log-v3-1.txt" 2>&1
findstr /C:"0 problems" "%NV%\check-log-v3-1.txt" >nul
if errorlevel 1 (
  echo NATIVITY-V3 - FAILED: Part 1 collision gate - see nativity-v3\check-log-v3-1.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: Part 1 collision gate - see status-nativity-v3.txt > status.txt
  exit /b 1
)
findstr /C:"ROUTE_CHECK 0 blocked segments" "%NV%\check-log-v3-1.txt" >nul
if errorlevel 1 (
  echo NATIVITY-V3 - FAILED: Part 1 route check - see nativity-v3\check-log-v3-1.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: Part 1 route check - see status-nativity-v3.txt > status.txt
  exit /b 1
)
"%BL%" -b --factory-startup -P "%NV%\part2\snat2.py" -- "%NV%\part2\check" 0 1980 1 > "%NV%\check-log-v3-2.txt" 2>&1
findstr /C:"0 problems" "%NV%\check-log-v3-2.txt" >nul
if errorlevel 1 (
  echo NATIVITY-V3 - FAILED: Part 2 collision gate - see nativity-v3\check-log-v3-2.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: Part 2 collision gate - see status-nativity-v3.txt > status.txt
  exit /b 1
)
findstr /C:"ROUTE_CHECK 0 blocked segments" "%NV%\check-log-v3-2.txt" >nul
if errorlevel 1 (
  echo NATIVITY-V3 - FAILED: Part 2 route check - see nativity-v3\check-log-v3-2.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: Part 2 route check - see status-nativity-v3.txt > status.txt
  exit /b 1
)
"%BL%" -b --factory-startup -P "%NV%\part3\snat3.py" -- "%NV%\part3\check" 0 2460 1 > "%NV%\check-log-v3-3.txt" 2>&1
findstr /C:"0 problems" "%NV%\check-log-v3-3.txt" >nul
if errorlevel 1 (
  echo NATIVITY-V3 - FAILED: Part 3 collision gate - see nativity-v3\check-log-v3-3.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: Part 3 collision gate - see status-nativity-v3.txt > status.txt
  exit /b 1
)
findstr /C:"ROUTE_CHECK 0 blocked segments" "%NV%\check-log-v3-3.txt" >nul
if errorlevel 1 (
  echo NATIVITY-V3 - FAILED: Part 3 route check - see nativity-v3\check-log-v3-3.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: Part 3 route check - see status-nativity-v3.txt > status.txt
  exit /b 1
)
set CHECK=
set NPCCHECK=
for /f "delims=" %%L in ('findstr /C:"COLLISION_CHECK" "%NV%\check-log-v3-1.txt"') do echo NATIVITY-V3 - gate P1 passed: %%L >> status-nativity-v3.txt
for /f "delims=" %%L in ('findstr /C:"COLLISION_CHECK" "%NV%\check-log-v3-2.txt"') do echo NATIVITY-V3 - gate P2 passed: %%L >> status-nativity-v3.txt
for /f "delims=" %%L in ('findstr /C:"COLLISION_CHECK" "%NV%\check-log-v3-3.txt"') do echo NATIVITY-V3 - gate P3 passed: %%L >> status-nativity-v3.txt

echo NATIVITY-V3 - step 2/3: EEVEE test stills... >> status-nativity-v3.txt
echo NATIVITY-V3 - step 2/3: EEVEE test stills... > status.txt
set ENGINE=EEVEE
set RES=1080x1920
set SAMPLES=32
rmdir /s /q "%NV%\preview1" 2>nul & mkdir "%NV%\preview1"
set STILLS=2.0,8.0,14.5,25.0,30.0,42.0,49.0,55.0,60.5
"%BL%" -b --factory-startup -P "%NV%\part1\snat1.py" -- "%NV%\preview1" 0 1860 > "%NV%\stills-log-v3-1.txt" 2>&1
rmdir /s /q "%NV%\preview2" 2>nul & mkdir "%NV%\preview2"
set STILLS=2.0,8.5,15.0,22.0,29.0,35.0,44.0,52.0,57.0,63.0
"%BL%" -b --factory-startup -P "%NV%\part2\snat2.py" -- "%NV%\preview2" 0 1980 > "%NV%\stills-log-v3-2.txt" 2>&1
rmdir /s /q "%NV%\preview3" 2>nul & mkdir "%NV%\preview3"
set STILLS=3.0,8.0,17.0,25.0,34.0,44.0,52.0,58.0,70.0,79.0
"%BL%" -b --factory-startup -P "%NV%\part3\snat3.py" -- "%NV%\preview3" 0 2460 > "%NV%\stills-log-v3-3.txt" 2>&1
set STILLS=
set /a NS1=0 & for %%F in ("%NV%\preview1\f_*.png") do set /a NS1+=1
set /a NS2=0 & for %%F in ("%NV%\preview2\f_*.png") do set /a NS2+=1
set /a NS3=0 & for %%F in ("%NV%\preview3\f_*.png") do set /a NS3+=1
if %NS1% EQU 0 (
  echo NATIVITY-V3 - FAILED: Part 1 stills produced no frames - see nativity-v3\stills-log-v3-1.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: stills P1 - see status-nativity-v3.txt > status.txt
  exit /b 1
)
if %NS2% EQU 0 (
  echo NATIVITY-V3 - FAILED: Part 2 stills produced no frames - see nativity-v3\stills-log-v3-2.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: stills P2 - see status-nativity-v3.txt > status.txt
  exit /b 1
)
if %NS3% EQU 0 (
  echo NATIVITY-V3 - FAILED: Part 3 stills produced no frames - see nativity-v3\stills-log-v3-3.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: stills P3 - see status-nativity-v3.txt > status.txt
  exit /b 1
)
echo NATIVITY-V3 - stills done: P1=%NS1% P2=%NS2% P3=%NS3% frames >> status-nativity-v3.txt

set SAMPLES=8
echo NATIVITY-V3 - step 3/3: render P1 STARTED: frames 0..1859 to nativity-v3\renders\POV_Nativity_Part1_v3_raw.mp4 >> status-nativity-v3.txt
echo NATIVITY-V3 - step 3/3: rendering Part 1 of 3 (long - leave it running)... > status.txt
set MP4=POV_Nativity_Part1_v3_raw.mp4
"%BL%" -b --factory-startup -P "%NV%\part1\snat1.py" -- "%NV%\renders" 0 1860 > "%NV%\render_log_v3_1.txt" 2>&1
set MP4=
if not exist "%NV%\renders\POV_Nativity_Part1_v3_raw.mp4.done" (
  echo NATIVITY-V3 - FAILED: Part 1 render did not finish - see nativity-v3\render_log_v3_1.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: render P1 - see status-nativity-v3.txt > status.txt
  exit /b 1
)
echo NATIVITY-V3 - render P1 done >> status-nativity-v3.txt
echo NATIVITY-V3 - step 3/3: render P2 STARTED: frames 0..1979 to nativity-v3\renders\POV_Nativity_Part2_v3_raw.mp4 >> status-nativity-v3.txt
echo NATIVITY-V3 - step 3/3: rendering Part 2 of 3 (long - leave it running)... > status.txt
set MP4=POV_Nativity_Part2_v3_raw.mp4
"%BL%" -b --factory-startup -P "%NV%\part2\snat2.py" -- "%NV%\renders" 0 1980 > "%NV%\render_log_v3_2.txt" 2>&1
set MP4=
if not exist "%NV%\renders\POV_Nativity_Part2_v3_raw.mp4.done" (
  echo NATIVITY-V3 - FAILED: Part 2 render did not finish - see nativity-v3\render_log_v3_2.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: render P2 - see status-nativity-v3.txt > status.txt
  exit /b 1
)
echo NATIVITY-V3 - render P2 done >> status-nativity-v3.txt
echo NATIVITY-V3 - step 3/3: render P3 STARTED: frames 0..2459 to nativity-v3\renders\POV_Nativity_Part3_v3_raw.mp4 >> status-nativity-v3.txt
echo NATIVITY-V3 - step 3/3: rendering Part 3 of 3 (long - leave it running)... > status.txt
set MP4=POV_Nativity_Part3_v3_raw.mp4
"%BL%" -b --factory-startup -P "%NV%\part3\snat3.py" -- "%NV%\renders" 0 2460 > "%NV%\render_log_v3_3.txt" 2>&1
set MP4=
if not exist "%NV%\renders\POV_Nativity_Part3_v3_raw.mp4.done" (
  echo NATIVITY-V3 - FAILED: Part 3 render did not finish - see nativity-v3\render_log_v3_3.txt >> status-nativity-v3.txt
  echo NATIVITY-V3 - FAILED: render P3 - see status-nativity-v3.txt > status.txt
  exit /b 1
)
echo NATIVITY-V3 - render P3 done >> status-nativity-v3.txt
echo NATIVITY-V3 - DONE: all three v3 raws rendered to nativity-v3\renders >> status-nativity-v3.txt
echo NATIVITY-V3 - DONE: all three v3 raws rendered - see status-nativity-v3.txt > status.txt
