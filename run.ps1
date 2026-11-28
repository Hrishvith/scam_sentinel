# One command on Windows without Docker: set up (first run only) and start Scam Sentinel.
#   powershell -ExecutionPolicy Bypass -File .\run.ps1          # the website on http://localhost:8765
#   powershell -ExecutionPolicy Bypass -File .\run.ps1 -App     # the Streamlit laptop app on http://localhost:8501
#   powershell -ExecutionPolicy Bypass -File .\run.ps1 -Test    # run the offline test suite instead
# No key is needed to start. For live calls put GNANI_API_KEY in .env (copy .env.example).
param([switch]$Test, [switch]$App)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$env:PYTHONUTF8 = "1"

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "First run: creating .venv and installing requirements..."
    if (Get-Command py -ErrorAction SilentlyContinue) { py -3 -m venv .venv } else { python -m venv .venv }
    & .\.venv\Scripts\python.exe -m pip install --quiet --upgrade pip
    & .\.venv\Scripts\python.exe -m pip install --quiet -r backend\requirements.txt
}
$py = (Resolve-Path ".venv\Scripts\python.exe").Path
Set-Location backend
if ($Test) {
    & $py -m pytest -q -p no:warnings
} elseif ($App) {
    & $py -m streamlit run app.py
} else {
    & $py phone_relay.py
}
