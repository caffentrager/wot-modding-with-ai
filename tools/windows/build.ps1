$ErrorActionPreference = 'Stop'
if ($args.Count -ne 2) { throw 'build.ps1 NAME VERSION' }
& "$PSScriptRoot/../.wot-local/py312/python.exe" -IB -X utf8 "$PSScriptRoot/build_mod.py" @args
exit $LASTEXITCODE
