#!/bin/bash
set -eu
source "$(dirname "$0")/runtime.sh"
wine "$py27" -EB dump27.py "Z:$(realpath "$pkg")"
python3 relations.py
python3 report.py
