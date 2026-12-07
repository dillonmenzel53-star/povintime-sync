@echo off
REM ============================================================
REM  TRUMP BLOCKY 3D - FULL Part 1 build (Roblox-kit form).
REM  60s / 1800 frames / 1080x1920 EEVEE, POV bleacher seat.
REM  Step 1: gate (CHECK) must print 0 problems.
REM  Step 2: test stills of the beats into fresh preview1.
REM  Step 3: full render -> trump\blocky3d\renders\
REM ============================================================
setlocal
cd /d "%~dp0"
set "HP=%~dp0trump\blocky3d"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo BLOCKY3D - FAILED: Blender 5.1 not found in Program Files > status-blocky3d.txt
  echo BLOCKY3D - FAILED: Blender not found - see status-blocky3d.txt > status.txt
  exit /b 1
)
if not exist "%HP%" mkdir "%HP%"
if not exist "%HP%\renders" mkdir "%HP%\renders"
if not exist "%HP%\preview1" mkdir "%HP%\preview1"
echo BLOCKY3D FULL - waiting for files to sync... > status-blocky3d.txt
echo BLOCKY3D FULL - waiting for files to sync... > status.txt
set /a WAITN=0
:waitloop
if exist "%HP%\sblocky1.py" goto filesready
set /a WAITN+=1
if %WAITN% GEQ 40 (
  echo BLOCKY3D - FAILED: files did not finish syncing >> status-blocky3d.txt
  echo BLOCKY3D - FAILED: files did not finish syncing - see status-blocky3d.txt >> status.txt
  exit /b 1
)
timeout /t 15 /nobreak >nul 2>&1
goto waitloop
:filesready
echo BLOCKY3D - step 1/3: gate check... >> status-blocky3d.txt
echo BLOCKY3D - step 1/3: gate check... > status.txt
set CHECK=1
"%BL%" -b --factory-startup -P "%HP%\sblocky1.py" -- "%HP%\check" 0 1800 > "%HP%\gate-log-blocky3d.txt" 2>&1
set CHECK=
findstr /C:"0 problems" "%HP%\gate-log-blocky3d.txt" >nul
if errorlevel 1 (
  echo BLOCKY3D - FAILED: gate - see trump\blocky3d\gate-log-blocky3d.txt >> status-blocky3d.txt
  echo BLOCKY3D - FAILED: gate - see status-blocky3d.txt >> status.txt
  exit /b 1
)
for /f "delims=" %%L in ('findstr /C:"BLOCKY_CHECK" "%HP%\gate-log-blocky3d.txt"') do echo BLOCKY3D - gate passed: %%L >> status-blocky3d.txt
echo BLOCKY3D - step 2/3: test stills... >> status-blocky3d.txt
echo BLOCKY3D - step 2/3: test stills... > status.txt
rmdir /s /q "%HP%\preview1" 2>nul & mkdir "%HP%\preview1"
set STILLS=24.0,27.8,31.5,49.3,55.0
"%BL%" -b --factory-startup -P "%HP%\sblocky1.py" -- "%HP%\preview1" 0 1800 > "%HP%\stills-log-blocky3d.txt" 2>&1
set STILLS=
set /a NS=0 & for %%F in ("%HP%\preview1\f_*.png") do set /a NS+=1
if %NS% EQU 0 (
  echo BLOCKY3D - FAILED: stills produced no frames - see trump\blocky3d\stills-log-blocky3d.txt >> status-blocky3d.txt
  echo BLOCKY3D - FAILED: stills - see status-blocky3d.txt >> status.txt
  exit /b 1
)
echo BLOCKY3D - stills done: %NS% frames >> status-blocky3d.txt
echo BLOCKY3D - step 3/3: FULL RENDER started at %DATE% %TIME% >> status-blocky3d.txt
echo BLOCKY3D - step 3/3: rendering full Part 1 (long - leave it running)... > status.txt
"%BL%" -b --factory-startup -P "%HP%\sblocky1.py" -- "%HP%\renders" 0 1800 > "%HP%\render-log-blocky3d.txt" 2>&1
if exist "%HP%\renders\POV_Trump_Part1_blocky_raw.mp4" if exist "%HP%\renders\POV_Trump_Part1_blocky_raw.mp4.done" (
  for %%F in ("%HP%\renders\POV_Trump_Part1_blocky_raw.mp4") do echo BLOCKY3D - DONE: full raw rendered, bytes=%%~zF finished at %DATE% %TIME% >> status-blocky3d.txt
  echo BLOCKY3D - DONE: full raw in trump\blocky3d\renders - see status-blocky3d.txt > status.txt
) else (
  echo BLOCKY3D - FAILED: render - see trump\blocky3d\render-log-blocky3d.txt >> status-blocky3d.txt
  echo BLOCKY3D - FAILED: render - see status-blocky3d.txt >> status.txt
  exit /b 1
)
