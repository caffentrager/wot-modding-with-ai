#!/bin/bash
set -eu
tools_dir=$(dirname "$(realpath "$0")")
local_dir="$tools_dir/.wot-local"
source "$tools_dir/wine-env.sh"
cd "$tools_dir/.."
[[ $# == 2 && "$2" =~ ^[0-9][a-zA-Z0-9._-]*$ ]] || { echo 'tools/build.sh NAME VERSION' >&2; exit 2; }
python3 tools/validate.py "$1"
wine "$py27" -EB tools/build.py "$1" "$2"
python3 tools/validate.py "$1" --version "$2"
