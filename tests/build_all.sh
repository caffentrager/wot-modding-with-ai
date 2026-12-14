#!/bin/bash
set -eu
cd "$(dirname "$(realpath "$0")")/.."
tools_dir="$PWD/tools"
local_dir="$tools_dir/.wot-local"
source "$tools_dir/wine-env.sh"
export PYTHONDONTWRITEBYTECODE=1
python3 - <<'PY'
import tempfile,subprocess,shutil
from pathlib import Path
from tools.create_mod import create
with tempfile.TemporaryDirectory(dir=Path('build').resolve() if Path('build').is_dir() else None) as tmp:
    root=Path(tmp)
    (root/'mods').mkdir()
    (root/'tools').mkdir()
    for name in ['build.py','build.sh','validate.py','wine-env.sh']:
        shutil.copy2(Path('tools')/name,root/'tools'/name)
    (root/'tools/py27').symlink_to(Path('tools/py27').resolve())
    for template in ['basic','hotkey','settings','ui']:
        mod=create('demo_'+template,template,root)
        subprocess.run([root/'tools/build.sh',mod.name,'0.1.0'],check=True)
PY
