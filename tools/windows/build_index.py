"""Run the staged index scripts with native Windows interpreters."""
import subprocess
import sys
from pathlib import Path


def main(snapshot):
    tools = Path(__file__).resolve().parents[1]
    python27 = tools / 'py27' / 'tools' / 'python.exe'
    if not python27.is_file():
        raise SystemExit(f'Missing Python 2.7: {python27}')
    py2 = [str(python27), '-EBS']
    py3 = [sys.executable, '-IB', '-X', 'utf8']
    for command in (
        [*py2, 'extract.py', snapshot],
        [*py3, 'classify.py', snapshot],
        [*py2, 'dump27.py', snapshot],
        [*py3, 'relations.py'],
        [*py3, 'report.py'],
    ):
        print('Running', *command[1:], flush=True)
        subprocess.run(command, cwd=snapshot.parent, check=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
