$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

$env:APP_HOST = "127.0.0.1"
$env:APP_PORT = "5000"

$APP_HOST = $env:APP_HOST
$APP_PORT = [int]$env:APP_PORT
$BASE_URL = "http://{0}:{1}" -f $APP_HOST, $APP_PORT

function Test-PortOpen {
  param([string]$HostName, [int]$Port)
  try {
    $client = New-Object System.Net.Sockets.TcpClient
    $iar = $client.BeginConnect($HostName, $Port, $null, $null)
    $ok = $iar.AsyncWaitHandle.WaitOne(150)
    if ($ok -and $client.Connected) { $client.Close(); return $true }
    $client.Close()
    return $false
  } catch { return $false }
}

function Wait-Health {
  param([string]$Url, [int]$TimeoutMs = 15000)
  $start = Get-Date
  while (((Get-Date) - $start).TotalMilliseconds -lt $TimeoutMs) {
    try {
      $r = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2
      if ($r.StatusCode -eq 200) { return $true }
    } catch { }
    Start-Sleep -Milliseconds 250
  }
  return $false
}

$venvActivate = Join-Path $PSScriptRoot ".venv\Scripts\Activate.ps1"
if (!(Test-Path $venvActivate)) {
  Write-Host "[ERROR] Missing venv activate: $venvActivate" -ForegroundColor Red
  Write-Host "Create venv: python -m venv .venv" -ForegroundColor Yellow
  exit 1
}
. $venvActivate

if (Test-PortOpen -HostName $APP_HOST -Port $APP_PORT) {
  Write-Host ("[INFO] Backend already running at {0}" -f $BASE_URL) -ForegroundColor Yellow
} else {
  $cmd = 'cd "{0}"; $env:APP_HOST="{1}"; $env:APP_PORT="{2}"; python -m backend.app' -f $PSScriptRoot, $APP_HOST, $APP_PORT
  Start-Process powershell -ArgumentList "-NoExit", "-Command", $cmd | Out-Null
  Write-Host "[INFO] Starting backend..." -ForegroundColor Cyan
}

$healthUrl = ("{0}/health" -f $BASE_URL)
$ready = Wait-Health -Url $healthUrl -TimeoutMs 15000

if ($ready) {
  Write-Host ("[OK] Backend ready: {0}" -f $healthUrl) -ForegroundColor Green
} else {
  Write-Host "[WARN] Health timeout - opening UI anyway." -ForegroundColor Yellow
}

Start-Process ($BASE_URL + "/") | Out-Null
Write-Host ("[OK] Opened: {0}/" -f $BASE_URL) -ForegroundColor Green
Write-Host "[INFO] Close the backend PowerShell window to stop it." -ForegroundColor Cyan
pip install flask sqlalchemy