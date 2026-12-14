#!/usr/bin/env python3
"""Refresh local WoT indexes after a game patch."""
import argparse, hashlib, os, shutil, sqlite3, subprocess, sys, tempfile
from pathlib import Path
from contextlib import closing

source = Path(__file__).resolve().parent
root = source
def default_package():
    path = source.parent / '.wot-local' / 'scripts.path'
    return os.environ.get('WOT_SCRIPTS_PKG') or (path.read_text().strip() if path.is_file() else None)

outputs = 'raw.jsonl classes.jsonl functions.sqlite primary.csv secondary.csv battle.csv summary.md code.tmp relations.sqlite linked.csv relations.md'.split()
tools = 'runtime.sh rebuild.sh relations.sh extract.py classify.py dump27.py relations.py report.py'.split()

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def valid(folder, sha, full=False):
    try:
        if not all((folder/name).stat().st_size or name == 'classes.jsonl' for name in outputs):
            return False
        if any(sha not in (folder/name).read_text() for name in ['summary.md','relations.md']):
            return False
        for name, query in [('functions.sqlite','select count(*) from functions'),
                            ('relations.sqlite',"select count(*) from nodes where kind='function'")]:
            with closing(sqlite3.connect((folder/name).as_uri()+'?mode=ro',uri=True)) as db:
                if full and db.execute('pragma integrity_check').fetchone()!=('ok',):
                    return False
                count=db.execute(query).fetchone()[0]
                if name=='functions.sqlite':
                    total=count
                    if not (folder/'classes.jsonl').stat().st_size and db.execute('select count(*) from classes').fetchone()[0]:
                        return False
                elif not count or count!=total or db.execute('select sha256 from metadata').fetchone()!=(sha,):
                    return False
        return True
    except (OSError,sqlite3.Error,UnicodeError):
        return False

def publish(stage):
    # Preserve the prior files by hard link before replacing any names.
    if not any((root/name).exists() for name in outputs):
        for name in outputs:
            (stage/name).replace(root/name)
        return
    backup=Path(tempfile.mkdtemp(prefix='previous-',dir=root))
    for name in outputs:
        if (root/name).is_file():
            os.link(root/name,backup/name)
    done=[]
    try:
        for name in outputs:
            (stage/name).replace(root/name)
            done.append(name)
    except BaseException:
        for name in reversed(done):
            if (backup/name).exists():
                (backup/name).replace(root/name)
            else:
                (root/name).replace(stage/name)
        raise
    print('이전 결과 보관:',backup)

def main():
    global root
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package',nargs='?',default=None,type=Path)
    parser.add_argument('--mod',help='신뢰하는 .wotmod를 저장할 별도 인덱스 이름')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--check',action='store_true',help='상태만 확인')
    mode.add_argument('--force',action='store_true',help='변경이 없어도 재구축')
    args=parser.parse_args()
    if not args.package and not args.mod and default_package():
        args.package=Path(default_package())
    if not args.package:
        parser.error('scripts.pkg 경로를 인자로 지정하거나 WOT_SCRIPTS_PKG를 설정하세요.')
    pkg=args.package.resolve()
    if not pkg.is_file():
        raise SystemExit('패키지 경로와 드라이브 연결을 확인하세요: '+str(pkg))
    if args.mod:
        import re
        if not re.fullmatch('[a-zA-Z0-9_-]+',args.mod) or pkg.suffix.lower()!='.wotmod':
            parser.error('--mod NAME requires a .wotmod and a simple name')
        root=source/'external'/args.mod
        root.mkdir(parents=True,exist_ok=True)
    elif pkg.suffix.lower()=='.wotmod':
        parser.error('외부 모드에는 --mod NAME을 지정하세요')
    with (root/'.update.lock').open('a') as lock:
        try:
            if os.name == 'nt':
                import msvcrt
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except (BlockingIOError, PermissionError):
            raise SystemExit('이미 갱신 작업이 실행 중입니다.')
        sha=digest(pkg)
        print(pkg.name,'SHA-256:',sha,flush=True)
        if not args.force and valid(root,sha):
            print('현재 패키지와 일치합니다. 재구축 생략.')
            return
        if args.check:
            print('갱신이 필요합니다.')
            raise SystemExit(1)
        with tempfile.TemporaryDirectory(prefix='.wot-stage-',dir=source.parent) as tmp:
            stage=Path(tmp)
            for name in tools:
                shutil.copy2(source/name,stage/name)
            snap=stage/'scripts.pkg'
            shutil.copyfile(pkg,snap)
            if digest(snap)!=sha: raise SystemExit('복사 중 원본 변경. 패치 완료 후 다시 실행하세요.')
            env=dict(os.environ)
            env.pop('PYTHONOPTIMIZE',None)
            if os.name == 'nt':
                runner = source.parent / 'windows' / 'build_index.py'
                subprocess.run([sys.executable, '-IB', '-X', 'utf8', str(runner), str(snap)],
                               cwd=stage, check=True, env=env)
            else:
                for step in ('rebuild.sh','relations.sh'):
                    print('실행:',step,flush=True)
                    subprocess.run([str(stage/step),str(snap)],cwd=stage,check=True,env=env)
            if not valid(stage,sha,full=True) or digest(pkg)!=sha:
                raise SystemExit('검증 실패 또는 원본 변경. 기존 결과를 유지합니다.')
            publish(stage)
            print('1~4단계 갱신 완료')

if __name__=='__main__':
    main()
