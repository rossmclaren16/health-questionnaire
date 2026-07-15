# NNC Q Health Questionnaire Launcher
# Starts Docker containers and launches the UI in the browser.
# Auto-detects project location — works from any user profile.

# Try to find the project directory (supports multiple user profiles)
$scriptPath = if ($MyInvocation.MyCommand.Definition) {
    Split-Path -Parent $MyInvocation.MyCommand.Definition
} else {
    # Fallback: search common profile paths when launched via shortcut
    $possiblePaths = @(
        "C:\Users\Reception\NNC Q\health-questionnaire",
        "C:\Users\nepea\NNC Q\health-questionnaire",
        "C:\Users\Public\NNC Q\health-questionnaire"
    )
    $found = $possiblePaths | Where-Object { Test-Path "$_\Launch-NNC-Q.ps1" } | Select-Object -First 1
    if (-not $found) {
        Write-Host "ERROR: Cannot find health-questionnaire project." -ForegroundColor Red
        Write-Host "Searched: $($possiblePaths -join ', ')" -ForegroundColor Red
        pause
        exit 1
    }
    $found
}
$projectDir = $scriptPath

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  NNC Q Health Questionnaire Launcher"   -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 1. Start Docker containers
Write-Host "[1/2] Starting Docker containers..." -ForegroundColor Yellow
Push-Location $projectDir
try {
    docker-compose up --build -d
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Docker failed. Falling back to local servers..." -ForegroundColor Red
        # Fallback: start backend and frontend locally
        Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "Set-Location '$projectDir\backend'; & '$projectDir\backend\venv\Scripts\python.exe' -m uvicorn main:app --host 0.0.0.0 --port 7865"
        Start-Sleep -Seconds 2
        Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "Set-Location '$projectDir\frontend'; npm run dev -- --port 3453"
    }
} catch {
    Write-Host "Docker not available. Starting local servers..." -ForegroundColor Red
    Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "Set-Location '$projectDir\backend'; & '$projectDir\backend\venv\Scripts\python.exe' -m uvicorn main:app --host 0.0.0.0 --port 7865"
    Start-Sleep -Seconds 2
    Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "Set-Location '$projectDir\frontend'; npm run dev -- --port 3453"
}
Pop-Location

# 2. Wait for backend to be ready, then open browser
Write-Host "[2/2] Waiting for servers to start..." -ForegroundColor Yellow
$maxWait = 120
$waited = 0
$healthReady = $false

while ($waited -lt $maxWait) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:7865/health" -UseBasicParsing -TimeoutSec 3 -ErrorAction Stop
        if ($response.StatusCode -eq 200) {
            $healthReady = $true
            break
        }
    } catch { }
    Start-Sleep -Seconds 2
    $waited += 2
    Write-Host "  Waiting... ($waited s)" -ForegroundColor Gray
}

if ($waited -ge $maxWait) {
    Write-Host ""
    Write-Host "Health check failed after 120 seconds." -ForegroundColor Red
    Write-Host "Checking container status..." -ForegroundColor Yellow
    docker ps -a
    Write-Host ""
    Write-Host "Backend logs:" -ForegroundColor Yellow
    docker logs health-questionnaire-backend --tail 20
    Write-Host ""
    Write-Host "Frontend logs:" -ForegroundColor Yellow
    docker logs health-questionnaire-frontend --tail 20
    Write-Host ""
    Write-Host "Open http://localhost:3453 manually." -ForegroundColor Red
} else {
    Write-Host ""
    Write-Host "Servers ready! Opening browser..." -ForegroundColor Green
    Start-Sleep -Seconds 1
    Start-Process "http://localhost:3453"
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  NNC Q is running at http://localhost:3453" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "To view container logs:" -ForegroundColor Gray
Write-Host "  Backend:  docker logs -f health-questionnaire-backend" -ForegroundColor Gray
Write-Host "  Frontend: docker logs -f health-questionnaire-frontend" -ForegroundColor Gray
Write-Host ""
Write-Host "Press Q to stop containers and exit..." -ForegroundColor Gray

while ($true) {
    $key = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    if ($key.Character -eq 'q' -or $key.Character -eq 'Q') {
        Write-Host ""
        Write-Host "Stopping containers..." -ForegroundColor Yellow
        docker-compose -f "$projectDir\docker-compose.yml" down
        break
    }
}
