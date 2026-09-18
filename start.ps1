# start.ps1
# A script to start both the LogiSycript Backend and Frontend

$backendPort = 8000
$frontendPort = 5173

Write-Host "Starting LogiSycript Development Servers..." -ForegroundColor Cyan

# Start Backend
Write-Host "Starting FastAPI Backend on port $backendPort..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend; .\venv\Scripts\Activate.ps1; uvicorn app.main:app --reload"

# Start Frontend
Write-Host "Starting Vite Frontend on port $frontendPort..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; npm run dev"

Write-Host "Both servers are starting in separate windows!" -ForegroundColor Cyan
Write-Host "Backend: http://127.0.0.1:$backendPort"
Write-Host "Frontend: http://localhost:$frontendPort"
