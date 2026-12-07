@echo off
REM ============================================================
REM  TRUMP BLOCKY 3D - STILLS ONLY test (Roblox-kit direction).
REM  Cube-built lighter-scale Blender proof: chart / shock / rise.
REM  NO full render. Files live in trump\blocky3d\; status goes to
REM  status-blocky3d.txt so the mirror can read it.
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
if not exist "%HP%\stills" mkdir "%HP%\stills"
echo BLOCKY3D - waiting for files to sync... > status-blocky3d.txt
echo BLOCKY3D - waiting for files to sync... > status.txt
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
rmdir /s /q "%HP%\stills" 2>nul & mkdir "%HP%\stills"
echo BLOCKY3D - rendering stills STARTED at %DATE% %TIME% >> status-blocky3d.txt
echo BLOCKY3D - rendering blocky3d test stills... > status.txt
"%BL%" -b --factory-startup -P "%HP%\sblocky1.py" -- "%HP%\stills" > "%HP%\render-log-blocky3d.txt" 2>&1
set /a NS=0 & for %%F in ("%HP%\stills\*.png") do set /a NS+=1
findstr /C:"Time:" "%HP%\render-log-blocky3d.txt" >> status-blocky3d.txt 2>nul
if %NS% EQU 0 (
  echo BLOCKY3D - FAILED: no stills produced - see trump\blocky3d\render-log-blocky3d.txt >> status-blocky3d.txt
  echo BLOCKY3D - FAILED: stills - see status-blocky3d.txt >> status.txt
  exit /b 1
)
echo BLOCKY3D - DONE: stills=%NS% finished at %DATE% %TIME% >> status-blocky3d.txt
echo BLOCKY3D - DONE: stills=%NS% in trump\blocky3d\stills - see status-blocky3d.txt > status.txt
