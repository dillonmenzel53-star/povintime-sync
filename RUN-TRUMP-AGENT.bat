@echo off
REM ============================================================
REM  TRUMP AGENT POV - Part 1 rebuild (blocky 3D, agent camera).
REM  60s / 1800 frames / 1080x1920 EEVEE.
REM  Step 1: gate (CHECK) must print 0 problems.
REM  Step 2: QA stills (scan/chart/whip/sprint/pile/rise).
REM  Step 3: full render -> trump\blocky3d\renders\
REM ============================================================
setlocal
cd /d "%~dp0"
set "HP=%~dp0trump\blocky3d"
set "BL=C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
if not exist "%BL%" for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do set "BL=%%D\blender.exe"
if not exist "%BL%" (
  echo AGENT - FAILED: Blender 5.1 not found in Program Files > status-agent.txt
  echo AGENT - FAILED: Blender not found - see status-agent.txt > status.txt
  exit /b 1
)
if not exist "%HP%" mkdir "%HP%"
if not exist "%HP%\renders" mkdir "%HP%\renders"
echo AGENT - waiting for files to sync... > status-agent.txt
echo AGENT - waiting for files to sync... > status.txt
set /a WAITN=0
:waitloop
if exist "%HP%\sblocky_agent.py" goto filesready
set /a WAITN+=1
if %WAITN% GEQ 40 (
  echo AGENT - FAILED: files did not finish syncing >> status-agent.txt
  echo AGENT - FAILED: files did not finish syncing - see status-agent.txt >> status.txt
  exit /b 1
)
timeout /t 15 /nobreak >nul 2>&1
goto waitloop
:filesready
echo AGENT - step 1/3: gate check... >> status-agent.txt
echo AGENT - step 1/3: gate check... > status.txt
set CHECK=1
"%BL%" -b --factory-startup -P "%HP%\sblocky_agent.py" -- "%HP%\check" 0 1800 > "%HP%\gate-log-agent.txt" 2>&1
set CHECK=
findstr /C:"0 problems" "%HP%\gate-log-agent.txt" >nul
if errorlevel 1 (
  echo AGENT - FAILED: gate - see trump\blocky3d\gate-log-agent.txt >> status-agent.txt
  echo AGENT - FAILED: gate - see status-agent.txt >> status.txt
  exit /b 1
)
for /f "delims=" %%L in ('findstr /C:"BLOCKY_CHECK" "%HP%\gate-log-agent.txt"') do echo AGENT - gate passed: %%L >> status-agent.txt
echo AGENT - step 2/3: QA stills... >> status-agent.txt
echo AGENT - step 2/3: QA stills... > status.txt
rmdir /s /q "%HP%\preview_agent" 2>nul & mkdir "%HP%\preview_agent"
set STILLS=14.5,24.0,27.8,33.0,41.0,50.5
"%BL%" -b --factory-startup -P "%HP%\sblocky_agent.py" -- "%HP%\preview_agent" 0 1800 > "%HP%\stills-log-agent.txt" 2>&1
set STILLS=
set /a NS=0 & for %%F in ("%HP%\preview_agent\f_*.png") do set /a NS+=1
if %NS% EQU 0 (
  echo AGENT - FAILED: stills produced no frames - see trump\blocky3d\stills-log-agent.txt >> status-agent.txt
  echo AGENT - FAILED: stills - see status-agent.txt >> status.txt
  exit /b 1
)
echo AGENT - stills done: %NS% frames >> status-agent.txt
echo AGENT - step 3/3: FULL RENDER started at %DATE% %TIME% >> status-agent.txt
echo AGENT - step 3/3: rendering full Part 1 (leave it running)... > status.txt
"%BL%" -b --factory-startup -P "%HP%\sblocky_agent.py" -- "%HP%\renders" 0 1800 > "%HP%\render-log-agent.txt" 2>&1
if exist "%HP%\renders\POV_Trump_Part1_agent_raw.mp4" if exist "%HP%\renders\POV_Trump_Part1_agent_raw.mp4.done" (
  for %%F in ("%HP%\renders\POV_Trump_Part1_agent_raw.mp4") do echo AGENT - DONE: full raw rendered, bytes=%%~zF finished at %DATE% %TIME% >> status-agent.txt
  echo AGENT - DONE: full raw in trump\blocky3d\renders - see status-agent.txt > status.txt
) else (
  echo AGENT - FAILED: render - see trump\blocky3d\render-log-agent.txt >> status-agent.txt
  echo AGENT - FAILED: render - see status-agent.txt >> status.txt
  exit /b 1
)
