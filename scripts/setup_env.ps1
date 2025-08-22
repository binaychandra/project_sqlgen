param(
    [switch]$Force
)

Write-Host "[SQLGen] Environment setup starting..." -ForegroundColor Cyan

if (Test-Path .venv -PathType Container) {
    if ($Force) {
        Write-Host "Removing existing .venv (Force specified)" -ForegroundColor Yellow
        Remove-Item -Recurse -Force .venv
    } else {
        Write-Host ".venv already exists. Use -Force to recreate." -ForegroundColor Green
    }
}

$env:UV_LINK_MODE = "copy"  # Avoid OneDrive hardlink issues

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "Installing uv (pip)" -ForegroundColor Yellow
    python -m pip install --upgrade pip
    python -m pip install uv
}

Write-Host "Syncing dependencies via uv" -ForegroundColor Cyan
uv sync

if ($LASTEXITCODE -ne 0) {
    Write-Host "uv sync encountered issues. Attempting manual pydeck install workaround." -ForegroundColor Yellow
    if (-not (Test-Path .venv)) {
        Write-Host "Creating venv manually" -ForegroundColor Yellow
        python -m venv .venv
    }
    .\.venv\Scripts\python -m pip install --upgrade pip
    .\.venv\Scripts\pip install pydeck==0.9.1 --no-cache-dir
}

Write-Host "Validating core imports" -ForegroundColor Cyan
.\.venv\Scripts\python - <<'PY'
try:
    import streamlit, pydeck, langchain, openai
    print("Imports OK")
except Exception as e:
    print("Import validation failed:", e)
PY

Write-Host "Setup complete." -ForegroundColor Green
