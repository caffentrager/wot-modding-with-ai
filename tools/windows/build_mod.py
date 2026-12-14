"""Build and validate mods using repository-local Windows runtimes."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from create_mod import create


def build(root, name, version):
    if not re.fullmatch(r'[0-9][a-zA-Z0-9._-]*', version):
        raise SystemExit('Invalid version')
    validate = [sys.executable, '-IB', '-X', 'utf8', 'tools/validate.py', name]
    subprocess.run(validate, cwd=root, check=True)
    subprocess.run([TOOLS / 'py27/tools/python.exe', '-EBS', 'tools/build.py',
                    name, version], cwd=root, check=True)
    subprocess.run([*validate, '--version', version], cwd=root, check=True)


def build_all():
    with tempfile.TemporaryDirectory(dir=TOOLS / '.wot-local') as tmp:
        root = Path(tmp)
        (root / 'tools').mkdir()
        (root / 'mods').mkdir()
        for script in ('build.py', 'validate.py'):
            shutil.copy2(TOOLS / script, root / 'tools')
        for template in ('basic', 'hotkey', 'settings', 'ui'):
            mod = create('demo_' + template, template, root)
            build(root, mod.name, '0.1.0')


if __name__ == '__main__':
    os.environ['TMP'] = os.environ['TEMP'] = str(TOOLS / '.wot-local')
    if sys.argv[1:] == ['--templates']:
        build_all()
    elif len(sys.argv) == 3:
        build(TOOLS.parent, *sys.argv[1:])
    else:
        raise SystemExit('Expected NAME VERSION or --templates')
