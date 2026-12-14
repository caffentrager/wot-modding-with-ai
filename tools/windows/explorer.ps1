$ErrorActionPreference = 'Stop'
$tools = Split-Path -Parent $PSScriptRoot
& "$tools/.wot-local/py312/python.exe" -IB -X utf8 "$tools/wot-explorer/events.py"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
Start-Process -FilePath "$tools/.wot-local/events.html"
