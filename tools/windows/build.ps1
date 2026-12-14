param(
    [Parameter(Mandatory=$true,Position=0)][string]$Name,
    [Parameter(Mandatory=$true,Position=1)][string]$Version,
    [switch]$NoDeploy
)
$ErrorActionPreference = 'Stop'
$python = "$PSScriptRoot/../.wot-local/py312/python.exe"
& $python -IB -X utf8 "$PSScriptRoot/build_mod.py" $Name $Version
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
if (-not $NoDeploy -and (Test-Path "$PSScriptRoot/../.wot-local/scripts.path")) {
    & $python -IB -X utf8 "$PSScriptRoot/deploy.py" $Name $Version
    exit $LASTEXITCODE
}
Write-Host 'Build only (deployment skipped)'
