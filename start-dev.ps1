<#
.SYNOPSIS
    Starts the TEIP backend (FastAPI, port 8000) and frontend (Vite, port 5173) together.

.DESCRIPTION
    Run from anywhere:  .\start-dev.ps1
    - Uses the project's .venv Python (falls back to `py` if .venv is missing).
    - Installs frontend dependencies on first run if node_modules is missing.
    - Waits until both servers respond, then opens the dashboard in the browser.
    - Press Ctrl+C to stop both servers.

.PARAMETER NoBrowser
    Do not open the browser once the servers are up.

.PARAMETER NoReload
    Start uvicorn without --reload.
#>
[CmdletBinding()]
param(
    [switch]$NoBrowser,
    [switch]$NoReload
)

$ErrorActionPreference = 'Stop'
$Root        = $PSScriptRoot
$FrontendDir = Join-Path $Root 'frontend'
$BackendPort = 8000
$FrontendPort = 5173

function Write-Step([string]$Message) { Write-Host "[TEIP] $Message" -ForegroundColor Cyan }

function Test-PortInUse([int]$Port) {
    $listener = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    return [bool]$listener
}

# Returns 'ready', 'exited' (the server process died) or 'slow' (still running but not answering yet).
# Probe 127.0.0.1, not localhost: on Windows, localhost tries IPv6 (::1) first and a refused ::1
# connection takes ~2 s before the IPv4 fallback, which made every probe time out.
function Wait-ForUrl([string]$Url, [int]$TimeoutSec, [System.Diagnostics.Process]$Process) {
    $deadline = (Get-Date).AddSeconds($TimeoutSec)
    while ((Get-Date) -lt $deadline) {
        if ($Process.HasExited) { return 'exited' }
        try {
            Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 5 | Out-Null
            return 'ready'
        } catch {
            Start-Sleep -Milliseconds 500
        }
    }
    if ($Process.HasExited) { return 'exited' }
    return 'slow'
}

function Stop-ProcessTree([System.Diagnostics.Process]$Process) {
    if ($Process -and -not $Process.HasExited) {
        # /T kills the child processes too (uvicorn reloader worker, node spawned by npm).
        & taskkill.exe /PID $Process.Id /T /F 2>$null | Out-Null
    }
}

# --- Pre-flight checks -------------------------------------------------------
$VenvPython = Join-Path $Root '.venv\Scripts\python.exe'
if (Test-Path $VenvPython) {
    $Python = $VenvPython
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    Write-Warning '.venv not found; using the system "py" launcher.'
    $Python = 'py'
} else {
    throw 'No Python found. Create the venv first: py -m venv .venv; .venv\Scripts\pip install -r requirements.txt'
}

if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) {
    throw 'npm not found. Install Node.js (https://nodejs.org) and reopen the terminal.'
}

foreach ($port in @($BackendPort, $FrontendPort)) {
    if (Test-PortInUse $port) {
        throw "Port $port is already in use. Stop the process using it, then run this script again."
    }
}

if (-not (Test-Path (Join-Path $FrontendDir 'node_modules'))) {
    Write-Step 'Installing frontend dependencies (first run)...'
    Push-Location $FrontendDir
    try {
        & npm.cmd install
        if ($LASTEXITCODE -ne 0) { throw 'npm install failed.' }
    } finally {
        Pop-Location
    }
}

# --- Start servers -----------------------------------------------------------
$backendArgs = @('-m', 'uvicorn', 'backend.app.main:app', '--port', $BackendPort)
if (-not $NoReload) { $backendArgs += '--reload' }

$backend = $null
$frontend = $null
try {
    Write-Step "Starting backend  -> http://localhost:$BackendPort/docs"
    $backend = Start-Process -FilePath $Python -ArgumentList $backendArgs `
        -WorkingDirectory $Root -NoNewWindow -PassThru

    Write-Step "Starting frontend -> http://localhost:$FrontendPort/"
    $frontend = Start-Process -FilePath 'npm.cmd' -ArgumentList @('run', 'dev') `
        -WorkingDirectory $FrontendDir -NoNewWindow -PassThru

    $checks = @(
        @{ Name = 'Backend';  Url = "http://127.0.0.1:$BackendPort/docs"; Timeout = 120; Process = $backend },
        @{ Name = 'Frontend'; Url = "http://127.0.0.1:$FrontendPort/";    Timeout = 60;  Process = $frontend }
    )
    foreach ($check in $checks) {
        switch (Wait-ForUrl $check.Url $check.Timeout $check.Process) {
            'exited' { throw "$($check.Name) stopped during startup. See the error output above." }
            # A slow answer is not a failure: keep the servers running instead of killing them.
            'slow'   { Write-Warning "$($check.Name) is running but did not answer $($check.Url) yet; continuing." }
        }
    }

    Write-Step 'Both servers are running. Press Ctrl+C to stop them.'
    if (-not $NoBrowser) { Start-Process "http://localhost:$FrontendPort/" }

    # Keep the script alive; stop if either server exits on its own.
    while (-not $backend.HasExited -and -not $frontend.HasExited) {
        Start-Sleep -Seconds 1
    }
    if ($backend.HasExited)  { Write-Warning "Backend exited (code $($backend.ExitCode))." }
    if ($frontend.HasExited) { Write-Warning "Frontend exited (code $($frontend.ExitCode))." }
} finally {
    Write-Step 'Stopping servers...'
    Stop-ProcessTree $frontend
    Stop-ProcessTree $backend
}
