# Creates a Python venv (.venv in the project root) for build_all.py / build_bom.py.
#   powershell -ExecutionPolicy Bypass -File build_enviroment\setup_venv.ps1
# Then:  .\.venv\Scripts\Activate.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$venv = Join-Path $root ".venv"
$req = Join-Path $PSScriptRoot "requirements.txt"   # package list

if (-not (Get-Command python -ErrorAction SilentlyContinue)) { throw "Python 3.9+ not found in PATH" }
if (-not (Test-Path $venv)) { python -m venv $venv }
& (Join-Path $venv "Scripts\python.exe") -m pip install --upgrade pip
& (Join-Path $venv "Scripts\python.exe") -m pip install -r $req
Write-Host "`nOK. Activate with: $venv\Scripts\Activate.ps1"
Write-Host "FreeCAD 1.1 itself must be installed separately (default: C:\Program Files\FreeCAD 1.1)."
