# Start Retain for local development on Windows (PowerShell).
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path

if (-not (Test-Path "$root\backend\.venv")) {
  Write-Host ">> Creating backend venv"
  python -m venv "$root\backend\.venv"
  & "$root\backend\.venv\Scripts\python.exe" -m pip install --upgrade pip -q
  & "$root\backend\.venv\Scripts\pip.exe" install -r "$root\backend\requirements.txt" -q
}
if (-not (Test-Path "$root\backend\.env")) {
  Copy-Item "$root\backend\.env.example" "$root\backend\.env"
  Write-Host ">> Copied backend/.env.example -> backend/.env (defaults to no AI)"
}

Write-Host ">> Starting backend on :8000"
Start-Process -NoNewWindow -FilePath "$root\backend\.venv\Scripts\python.exe" `
  -ArgumentList "-m","uvicorn","app.main:app","--host","127.0.0.1","--port","8000","--reload" `
  -WorkingDirectory "$root\backend"

Write-Host ">> Starting frontend on :5173"
Start-Process -NoNewWindow -FilePath "npm" -ArgumentList "run","dev" -WorkingDirectory "$root\frontend"

Write-Host "`nOpen http://localhost:5173 — Ctrl+C in each window to stop."