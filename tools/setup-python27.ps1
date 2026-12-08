# Download a portable Python 2.7.18 (NuGet package "python2") into tools\py27.
# No installer / admin rights needed (an MSI install can fail with exit code 1618 when another
# installer is running). The WoT client only loads Python 2.7 bytecode, so mods must be built with it.
#   .\tools\setup-python27.ps1
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$dl = Join-Path $PSScriptRoot '_download'
$dest = Join-Path $PSScriptRoot 'py27'
$zip = Join-Path $dl 'python2.zip'

New-Item -ItemType Directory -Force $dl | Out-Null
if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }

Invoke-WebRequest -Uri 'https://www.nuget.org/api/v2/package/python2/2.7.18' -OutFile $zip -UseBasicParsing
Expand-Archive -Path $zip -DestinationPath $dest -Force

$py = Join-Path $dest 'tools\python.exe'
& $py --version
Write-Host "OK. Build with: $py tools\build.py <mod_folder> <version>"
