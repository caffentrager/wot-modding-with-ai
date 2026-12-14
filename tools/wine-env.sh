export PATH="$local_dir/bin:$PATH" WINEDEBUG="${WINEDEBUG:--all}"
prefix="$tools_dir/.wot-wine"
if [[ -d "$local_dir/prefix" ]]; then prefix=$(realpath "$local_dir/prefix"); fi
export WINEPREFIX="${WINEPREFIX:-$prefix}"
py27="$tools_dir/py27/tools/python.exe"
if [[ ! -f "$py27" ]] || ! command -v wine >/dev/null; then
    echo 'Wine과 tools/py27/tools/python.exe가 필요합니다.' >&2
    exit 1
fi
