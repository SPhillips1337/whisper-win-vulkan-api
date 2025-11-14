param(
    [string]$RepoUrl = 'https://github.com/ggerganov/whisper.cpp.git',
    [string]$CloneDir = "$PWD\whisper.cpp"
)

function Ensure-Command($cmd) {
    $null = Get-Command $cmd -ErrorAction SilentlyContinue
    if ($LASTEXITCODE -ne 0 -and -not $?) {
        # Get-Command doesn't always set exit codes reliably; check again
        if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) {
            Write-Error "$cmd not found in PATH. Please install it and re-run."
            exit 1
        }
    }
}

Write-Host "Checking prerequisites..."
Get-Command git -ErrorAction Stop | Out-Null
Get-Command cmake -ErrorAction Stop | Out-Null

if (-not (Test-Path $CloneDir)) {
    Write-Host "Cloning whisper.cpp into $CloneDir"
    git clone $RepoUrl $CloneDir
} else {
    Write-Host "Using existing clone at $CloneDir"
}

Push-Location $CloneDir

# Create build directory and configure with Vulkan
if (-not (Test-Path build)) { New-Item -ItemType Directory -Name build | Out-Null }
Write-Host "Configuring CMake (Vulkan enabled)..."
cmake -S . -B build -DGGML_USE_VULKAN=ON -DCMAKE_BUILD_TYPE=Release

Write-Host "Building (Release)..."
cmake --build build --config Release -- /m

Write-Host "Build finished. The CLI binary should be under build\\ (Release)."
Pop-Location
