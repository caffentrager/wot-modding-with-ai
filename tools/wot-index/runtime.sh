# Sourced from wot-index or a sibling staging directory under tools.
tools_dir=$(realpath "$(dirname "${BASH_SOURCE[0]}")/..")
local_dir="$tools_dir/.wot-local"
pkg="${1:-${WOT_SCRIPTS_PKG:-}}"
if [[ -z "$pkg" && -f "$local_dir/scripts.path" ]]; then
    pkg=$(<"$local_dir/scripts.path")
fi
if [[ ! -f "$pkg" ]]; then
    echo 'scripts.pkg 경로를 인자로 지정하세요.' >&2
    exit 1
fi
pkg=$(realpath "$pkg")
cd "$(dirname "${BASH_SOURCE[0]}")"
source "$tools_dir/wine-env.sh"
