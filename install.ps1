$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (!(Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    winget install --id Gyan.FFmpeg --exact
    $env:Path += ";$env:LOCALAPPDATA\Microsoft\WinGet\Links"
}
py -3.12 -m venv .venv
if ($LASTEXITCODE) { throw "Install Python 3.12 x64 with the py launcher" }
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements.txt pysdl2-dll==2.32.0
if ($LASTEXITCODE) { throw "Dependency installation failed" }
& $python -m pip check
if ($LASTEXITCODE) { throw "Dependency conflict" }
& $python run.py --dry-run | Out-Null
if ($LASTEXITCODE) { throw "Sample validation failed" }
& $python run.py --doctor
if ($LASTEXITCODE) { throw "Check FFmpeg for flite, ass and libx264 support" }
