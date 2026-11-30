@echo off
REM ============================================================
REM  PovInTime sync - ONE-TIME installer.
REM  Run this once. After that, production files arrive in the
REM  Pompeii_RTX_pack folder on their own and Patrick can start
REM  stills/renders himself. No more moving files by hand.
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
echo Installing the PovInTime sync watcher into:
echo   %PACK%
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://raw.githubusercontent.com/dillonmenzel53-star/povintime-sync/main/pit-sync.ps1' -OutFile '%PACK%\pit-sync.ps1'"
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
echo Done. The watcher is running now and starts itself at every login.
echo You never have to move a production file again.
pause
