# Forward update.py arguments without changing the caller's environment.
$ErrorActionPreference = 'Stop'
$tools = Split-Path -Parent $PSScriptRoot
$localDir = Join-Path $tools '.wot-local'
$python = Join-Path $localDir 'py312\python.exe'
$oldTemp, $oldTmp = $env:TEMP, $env:TMP
try {
    $env:TEMP = $env:TMP = $localDir
    & $python -IB -X utf8 (Join-Path $tools 'wot-index\update.py') @args
    $result = $LASTEXITCODE
} finally {
    $env:TEMP, $env:TMP = $oldTemp, $oldTmp
}
exit $result
