# Fetch the WoT client scripts for READING ONLY (not committed, see .gitignore) from
# https://github.com/izeberg/wot-src using a partial + sparse clone, so only the folders needed
# for typical mods are downloaded (a full clone is large).
#   .\tools\fetch-client-source.ps1 [-Dest ref\wot-src] [-Branch EU]
# Add more folders afterwards with:  git -C ref\wot-src sparse-checkout add <path>
param(
    [string]$Dest = (Join-Path (Split-Path -Parent $PSScriptRoot) 'ref\wot-src'),
    [string]$Branch = 'EU'
)
$ErrorActionPreference = 'Stop'

$paths = @(
    'sources/res/scripts/client',          # client Python (gui, Vehicle.py, Avatar.py, ...)
    'sources/res/scripts/client_common',
    'sources/res/scripts/common',          # items/vehicles.py, constants.py, ...
    'sources/res/scripts/item_defs',
    'sources-as3/gui_battle'               # ActionScript of the battle UI (read only; editing needs Flash tooling)
)

git clone --filter=blob:none --no-checkout --depth 1 --branch $Branch https://github.com/izeberg/wot-src.git $Dest
git -C $Dest sparse-checkout set @paths
git -C $Dest checkout $Branch
git -C $Dest log --oneline -1
Write-Host "Done: $Dest"
