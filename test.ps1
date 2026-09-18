# test.ps1
# A script to run pytest with the correct PYTHONPATH

Write-Host "Running Backend Tests..." -ForegroundColor Cyan

$env:PYTHONPATH = "d:\LogiSycript\backend"

cd backend
.\venv\Scripts\Activate.ps1
pytest

Write-Host "Tests complete." -ForegroundColor Green
