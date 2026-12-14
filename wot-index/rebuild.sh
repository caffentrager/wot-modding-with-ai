#!/bin/bash
set -eu
cd "$(dirname "$(realpath "$0")")"
export WINEPREFIX="$PWD/../mod-build-prefix" PATH="$PWD/../wine-12.0-rc2-amd64-wow64/bin:$PATH" WINEDEBUG=-all
pkg="${1:-/run/media/choi/새 볼륨2/Wargaming.net/World_of_Tanks_ASIA/res/packages/scripts.pkg}"
wine ../wot-modding-with-ai/tools/py27/tools/python.exe -EB extract.py "Z:$(realpath "$pkg")"
python3 classify.py "$pkg"
