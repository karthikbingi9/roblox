$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (!(Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    winget install --id Gyan.FFmpeg --exact
    $env:Path += ";$env:LOCALAPPDATA\Microsoft\WinGet\Links"
}
python -m venv .venv
if ($LASTEXITCODE) { throw "Install Python 3.12 x64 on PATH" }
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements.txt tzdata==2025.2 pysdl2-dll==2.32.0
if ($LASTEXITCODE) { throw "Dependency installation failed" }
& $python run.py --doctor
if ($LASTEXITCODE) { throw "Check FFmpeg for flite, ass and libx264 support" }
