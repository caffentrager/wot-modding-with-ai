#!/bin/bash
set -eu
source "$(dirname "$0")/runtime.sh"
wine "$py27" -EB extract.py "Z:$(realpath "$pkg")"
python3 classify.py "$pkg"
