# Create venv, install deps, and run the FastAPI app
$venvDir = "$PWD\.venv"
if (-not (Test-Path $venvDir)) {
    python -m venv $venvDir
}

#$activate = "$venvDir\Scripts\Activate.ps1"
#Write-Host "Activating venv: $activate"
#.
#& $activate

Write-Host "Installing Python dependencies..."
python -m pip install -r requirements.txt

Write-Host "Set WHISPER_BIN and MODEL_PATH environment variables if needed."
Write-Host "Starting uvicorn on port 8123..."
# Adjust env vars as needed before running
python -m uvicorn app:app --host 0.0.0.0 --port 8123
