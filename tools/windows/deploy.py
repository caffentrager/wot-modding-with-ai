"""Deploy a validated build to the configured WoT client."""
import hashlib

from pathlib import Path
import re
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

TOOLS = Path(__file__).resolve().parents[1]
LOCAL = TOOLS / '.wot-local'
sys.path.insert(0, str(TOOLS))
from validate import validate


def destination(game):
    version = ET.parse(game / 'version.xml').findtext('version', '')
    match = re.search(r'\bv\.\s*(\d+(?:\.\d+){2,4})\b', version)
    if not match:
        raise ValueError('Unknown client version')
    rel = Path('mods') / match[1]
    paths = ET.parse(game / 'paths.xml').findall('./Paths/Path')
    if not any(Path((p.text or '').strip()) == rel and p.get('mask') == '*.wotmod' for p in paths):
        raise ValueError('paths.xml disagrees with version.xml')
    dest = game / rel
    if not dest.is_dir() or dest.resolve() != dest:
        raise ValueError('Missing or redirected mod directory')
    return dest


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def same_contents(source, target):
    # ZIP timestamps can differ even if all packaged files are identical.
    with zipfile.ZipFile(source) as a, zipfile.ZipFile(target) as b:
        if sorted(a.namelist()) != sorted(b.namelist()):
            return False
        return all(b.getinfo(n).compress_type == zipfile.ZIP_STORED
                   and a.getinfo(n).file_size == b.getinfo(n).file_size
                   and a.read(n) == b.read(n) for n in a.namelist())


def install(source, ident, dest, local):
    target = dest / source.name
    previous = []
    for path in dest.rglob('*.wotmod'):
        if path.resolve() != path:
            raise ValueError('Redirected package: ' + str(path))
        with zipfile.ZipFile(path) as archive:
            if 'meta.xml' not in archive.namelist():
                continue
            if archive.getinfo('meta.xml').file_size > 1048576:
                raise ValueError('Oversized metadata: ' + str(path))
            if ET.fromstring(archive.read('meta.xml')).findtext('id', '').strip() == ident:
                previous.append(path)
    if target.exists() and target not in previous:
        raise ValueError('Unrelated file at destination')
    sha = digest(source)
    if previous == [target] and same_contents(source, target):
        print('Already installed:', target, digest(target))
        return
    moved = []
    with tempfile.TemporaryDirectory(dir=dest, prefix='.deploy-') as tmp:
        stage = Path(tmp) / 'package.tmp'
        shutil.copyfile(source, stage)
        if digest(stage) != sha:
            raise OSError('Staged file checksum mismatch')
        if previous:
            backup = Path(tempfile.mkdtemp(dir=local, prefix='backup-'))
            print('Backup:', backup)
        try:
            for old in previous:
                saved = backup / old.relative_to(dest)
                saved.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(old), str(saved))
                moved.append((old, saved))
            stage.rename(target)
        except BaseException:
            for old, saved in reversed(moved):
                shutil.move(str(saved), str(old))
            raise
    print('Installed:', target, sha)


if __name__ == '__main__':
    name, version = sys.argv[1:]
    ident = validate(name, version)
    pkg = Path((LOCAL / 'scripts.path').read_text(encoding='utf-8-sig').strip()).resolve(strict=True)
    if pkg.parts[-3:] != ('res', 'packages', 'scripts.pkg'):
        raise ValueError('Unexpected scripts.path')
    install(TOOLS.parent / 'dist' / (ident + '_' + version + '.wotmod'),
            ident, destination(pkg.parents[2]), LOCAL)

