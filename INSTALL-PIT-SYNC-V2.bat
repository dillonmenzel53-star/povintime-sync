@echo off
REM ============================================================
REM  PovInTime sync - watcher v2 updater.
REM  Run this once. It stops the old watcher, swaps in the new
REM  one (which reads the file feed from two addresses, so a
REM  stale cache cannot stall it), and starts it again.
REM ============================================================
setlocal
set "PACK=%USERPROFILE%\Desktop\Pompeii_RTX_pack"
if not exist "%PACK%" (
  echo Could not find the pack folder:
  echo   %PACK%
  echo Tell Patrick.
  pause
  exit /b 1
)
echo Stopping the old watcher...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-CimInstance Win32_Process -Filter \"Name='powershell.exe'\" | Where-Object { $_.CommandLine -like '*pit-sync.ps1*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
echo Downloading the new watcher...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://github.com/dillonmenzel53-star/povintime-sync/raw/refs/heads/main/pit-sync.ps1' -OutFile '%PACK%\pit-sync.ps1'"
if not exist "%PACK%\pit-sync.ps1" (
  echo.
  echo Download failed. Check the internet connection and run me again.
  pause
  exit /b 1
)
set "STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
> "%STARTUP%\pit-sync-start.bat" echo @echo off
>>"%STARTUP%\pit-sync-start.bat" echo start "" /min powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%PACK%\pit-sync.ps1"
start "" /min powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%PACK%\pit-sync.ps1"
echo.
echo Done. Watcher v2 is running and starts itself at every login.
pause
