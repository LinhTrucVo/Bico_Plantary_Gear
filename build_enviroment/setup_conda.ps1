# Creates a conda env "planetary-reducer" for build_all.py / build_bom.py.
#   powershell -ExecutionPolicy Bypass -File build_enviroment\setup_conda.ps1
# Then:  conda activate planetary-reducer
$ErrorActionPreference = "Stop"
$name = "planetary-reducer"
$req = Join-Path $PSScriptRoot "requirements.txt"   # package list

if (-not (Get-Command conda -ErrorAction SilentlyContinue)) { throw "conda not found in PATH (open Anaconda/Miniconda Prompt)" }
$exists = conda env list | Select-String -Pattern "^$name\s"
if (-not $exists) { conda create -y -n $name python=3.11 pip }
conda run -n $name python -m pip install --upgrade pip
conda run -n $name python -m pip install -r $req
Write-Host "`nOK. Activate with: conda activate $name"
Write-Host "FreeCAD 1.1 itself must be installed separately (default: C:\Program Files\FreeCAD 1.1)."
