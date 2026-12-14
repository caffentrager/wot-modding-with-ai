$ErrorActionPreference = 'Stop'
& "$PSScriptRoot/../.wot-local/py312/python.exe" -IB -X utf8 "$PSScriptRoot/build_mod.py" --templates
exit $LASTEXITCODE
