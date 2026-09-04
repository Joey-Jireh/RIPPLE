$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$RootDir = Split-Path -Parent $ScriptDir
Set-Location $RootDir

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " RIPPLE - Replicated Intelligent Peer-to-Peer Local Exchange" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# 1. Virtual Environment Setup
$VenvPython = Join-Path $RootDir "network\.venv\Scripts\python.exe"
if (!(Test-Path $VenvPython)) {
    $VenvPython = Join-Path $RootDir ".venv\Scripts\python.exe"
}
if (!(Test-Path $VenvPython)) {
    Write-Host "[1/4] Creating Python virtual environment..." -ForegroundColor Yellow
    python -m venv .venv
    $VenvPython = Join-Path $RootDir ".venv\Scripts\python.exe"
}

# 2. Dependencies
Write-Host "[2/4] Installing Python requirements..." -ForegroundColor Yellow
& $VenvPython -m pip install -r requirements.txt -q

# 3. Seed Valid PDFs & Database
if (!(Test-Path (Join-Path $RootDir "cache_storage\CSM352_Computer_Architecture_Cache_Memory.pdf"))) {
    Write-Host "[3/4] Generating valid PDF materials and seeding database..." -ForegroundColor Yellow
    & $VenvPython scripts\reseed_valid_pdfs.py
}

# 4. Frontend Build
$FrontendDist = Join-Path $RootDir "frontend\dist"
if (!(Test-Path $FrontendDist)) {
    Write-Host "[4/4] Building React SPA production bundle..." -ForegroundColor Yellow
    Push-Location frontend
    npm install
    npm run build
    Pop-Location
}


Write-Host "[SUCCESS] Launching Unified RIPPLE Server at http://localhost:8000..." -ForegroundColor Green
& $VenvPython -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
