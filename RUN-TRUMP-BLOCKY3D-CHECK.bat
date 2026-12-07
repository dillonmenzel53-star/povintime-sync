@echo off
REM ============================================================
REM  TRUMP BLOCKY 3D - gate + test stills ONLY (no full render).
REM  Verifies the torso-keyframe fix before the long render.
REM ============================================================
setlocal
cd /d "%~dp0"
set "HP=%~dp0trump\blocky3d"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo BLOCKY3D CHECK - FAILED: Blender 5.1 not found > status-blocky3d.txt
  echo BLOCKY3D CHECK - FAILED: Blender not found - see status-blocky3d.txt > status.txt
  exit /b 1
)
if not exist "%HP%" mkdir "%HP%"
echo BLOCKY3D CHECK - waiting for files to sync... > status-blocky3d.txt
echo BLOCKY3D CHECK - waiting for files to sync... > status.txt
set /a WAITN=0
:waitloop
if exist "%HP%\sblocky1.py" goto filesready
set /a WAITN+=1
if %WAITN% GEQ 40 (
  echo BLOCKY3D CHECK - FAILED: files did not finish syncing >> status-blocky3d.txt
  echo BLOCKY3D CHECK - FAILED: sync - see status-blocky3d.txt >> status.txt
  exit /b 1
)
timeout /t 15 /nobreak >nul 2>&1
goto waitloop
:filesready
echo BLOCKY3D CHECK - step 1/2: gate check... >> status-blocky3d.txt
echo BLOCKY3D CHECK - step 1/2: gate check... > status.txt
set CHECK=1
"%BL%" -b --factory-startup -P "%HP%\sblocky1.py" -- "%HP%\check" 0 1800 > "%HP%\gate-log-blocky3d.txt" 2>&1
set CHECK=
findstr /C:"0 problems" "%HP%\gate-log-blocky3d.txt" >nul
if errorlevel 1 (
  echo BLOCKY3D CHECK - FAILED: gate - see trump\blocky3d\gate-log-blocky3d.txt >> status-blocky3d.txt
  echo BLOCKY3D CHECK - FAILED: gate - see status-blocky3d.txt >> status.txt
  exit /b 1
)
for /f "delims=" %%L in ('findstr /C:"BLOCKY_CHECK" "%HP%\gate-log-blocky3d.txt"') do echo BLOCKY3D CHECK - gate passed: %%L >> status-blocky3d.txt
echo BLOCKY3D CHECK - step 2/2: test stills... >> status-blocky3d.txt
echo BLOCKY3D CHECK - step 2/2: test stills... > status.txt
rmdir /s /q "%HP%\preview5" 2>nul & mkdir "%HP%\preview5"
set STILLS=12.0,16.0,24.0,27.8,49.3
"%BL%" -b --factory-startup -P "%HP%\sblocky1.py" -- "%HP%\preview5" 0 1800 > "%HP%\stills-log-blocky3d.txt" 2>&1
set STILLS=12.0,16.0,24.0,27.8,49.3
set /a NS=0 & for %%F in ("%HP%\preview5\f_*.png") do set /a NS+=1
if %NS% EQU 0 (
  echo BLOCKY3D CHECK - FAILED: stills produced no frames - see trump\blocky3d\stills-log-blocky3d.txt >> status-blocky3d.txt
  echo BLOCKY3D CHECK - FAILED: stills - see status-blocky3d.txt >> status.txt
  exit /b 1
)
echo BLOCKY3D CHECK - DONE: stills=%NS% in trump\blocky3d\preview5 finished at %DATE% %TIME% >> status-blocky3d.txt
echo BLOCKY3D CHECK - DONE: stills in trump\blocky3d\preview5 - see status-blocky3d.txt > status.txt
