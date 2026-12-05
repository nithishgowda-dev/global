$ErrorActionPreference = "Stop"

$Root = $PSScriptRoot
$BackendDir = Join-Path $Root "backend"
$FrontendDir = Join-Path $Root "frontend"
$PythonExe = Join-Path $BackendDir ".venv\Scripts\python.exe"

if (-not (Test-Path $PythonExe)) {
    throw "Backend virtualenv python not found at $PythonExe"
}

Write-Host "Seeding database and ingesting 6-language AI knowledge base..." -ForegroundColor Cyan
Push-Location $BackendDir
try {
    & $PythonExe -m scripts.seed_data
    if ($LASTEXITCODE -ne 0) { throw "scripts.seed_data failed with exit code $LASTEXITCODE" }

    & $PythonExe -m scripts.ingest_knowledge
    if ($LASTEXITCODE -ne 0) { throw "scripts.ingest_knowledge failed with exit code $LASTEXITCODE" }
}
finally {
    Pop-Location
}

Write-Host "Starting FastAPI backend on http://127.0.0.1:8000 ..." -ForegroundColor Green
$BackendProc = Start-Process -FilePath $PythonExe `
    -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000" `
    -WorkingDirectory $BackendDir `
    -NoNewWindow -PassThru

try {
    # Wait briefly for backend health check
    $ready = $false
    for ($i = 0; $i -lt 20; $i++) {
        try {
            $res = Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -TimeoutSec 2
            if ($res.status -eq "ok") {
                $ready = $true
                break
            }
        }
        catch {
            Start-Sleep -Milliseconds 500
        }
    }
    if (-not $ready) {
        throw "Backend did not become healthy on http://127.0.0.1:8000/health"
    }

    Write-Host "Starting Frontend (Vite) on http://127.0.0.1:5173 ..." -ForegroundColor Green
    Write-Host "Press Ctrl+C to stop both frontend and backend." -ForegroundColor Yellow

    Push-Location $FrontendDir
    try {
        npm run dev -- --host 127.0.0.1 --port 5173
    }
    finally {
        Pop-Location
    }
}
finally {
    if ($BackendProc -and -not $BackendProc.HasExited) {
        Write-Host "Stopping FastAPI backend (PID $($BackendProc.Id))..." -ForegroundColor Yellow
        Stop-Process -Id $BackendProc.Id -Force -ErrorAction SilentlyContinue
    }
}
