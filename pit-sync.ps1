# pit-sync.ps1 - PovInTime PC sync watcher v2. Lives in the Pompeii_RTX_pack root.
# Pulls the current production files from the povintime-sync GitHub repo and,
# when the manifest names a run, launches that bat once. Logs to sync-status.txt
# and stamps sync-heartbeat.txt every loop (both are visible to Patrick via Serve).
# v2: tries two feed addresses per fetch (github.com raw first, then
# raw.githubusercontent.com) so a stale cache on one cannot stall the sync.
$ErrorActionPreference = 'Continue'
$mtx = New-Object System.Threading.Mutex($false, 'PitSyncMutex')
if (-not $mtx.WaitOne(0)) { exit }

$Pack   = $PSScriptRoot
$Bases  = @('https://github.com/dillonmenzel53-star/povintime-sync/raw/refs/heads/main',
            'https://raw.githubusercontent.com/dillonmenzel53-star/povintime-sync/main')
$StateF = Join-Path $Pack '.pit-sync-state.json'
$LogF   = Join-Path $Pack 'sync-status.txt'
$BeatF  = Join-Path $Pack 'sync-heartbeat.txt'

function Log($m) {
  $line = "[{0}] {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $m
  Add-Content -Path $LogF -Value $line -Encoding UTF8
}
function Md5($p) { if (Test-Path $p) { (Get-FileHash -Algorithm MD5 -Path $p).Hash.ToLower() } else { '' } }
function FetchJson($name) {
  $ts = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
  foreach ($b in $Bases) {
    try { return Invoke-RestMethod -Uri "$b/$name`?t=$ts" -TimeoutSec 20 } catch {}
  }
  throw "fetch failed: $name"
}
function FetchFile($name, $dest) {
  $ts = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
  foreach ($b in $Bases) {
    try { Invoke-WebRequest -Uri "$b/$name`?t=$ts" -OutFile $dest -TimeoutSec 60; return $true } catch {}
  }
  return $false
}

$state = @{ lastRun = '' }
if (Test-Path $StateF) { try { $state = Get-Content $StateF -Raw | ConvertFrom-Json } catch {} }

Log 'pit-sync v2 started'
while ($true) {
  try {
    $man = FetchJson 'manifest.json'
    foreach ($prop in $man.files.PSObject.Properties) {
      $name = $prop.Name; $want = [string]$prop.Value
      $dest = Join-Path $Pack $name
      if ((Md5 $dest) -ne $want) {
        $tmp = "$dest.dl"
        if (FetchFile $name $tmp) {
          if ((Md5 $tmp) -eq $want) {
            if ($name -like '*.bat') {
              $txt = [IO.File]::ReadAllText($tmp) -replace "`r`n", "`n" -replace "`n", "`r`n"
              [IO.File]::WriteAllText($tmp, $txt)
            }
            Move-Item -Force $tmp $dest
            Log "synced $name"
          } else {
            Remove-Item $tmp -ErrorAction SilentlyContinue
            Log "hash mismatch on $name - skipped"
          }
        } else {
          Log "download failed on $name - will retry"
        }
      }
    }
    if ($man.run -and $man.run.id -and ($man.run.id -ne $state.lastRun)) {
      $bat = Join-Path $Pack ([string]$man.run.bat)
      if (Test-Path $bat) {
        Log "launching $($man.run.bat) (run id $($man.run.id))"
        Start-Process -FilePath $bat -WorkingDirectory $Pack
        $state.lastRun = [string]$man.run.id
        $state | ConvertTo-Json | Set-Content $StateF -Encoding UTF8
      } else {
        Log "run requested but bat missing: $($man.run.bat)"
      }
    }
    Set-Content -Path $BeatF -Value (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') -Encoding UTF8
  } catch {
    Log ('error: ' + $_.Exception.Message)
  }
  Start-Sleep -Seconds 30
}
