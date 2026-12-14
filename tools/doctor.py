"""Check local prerequisites without downloading anything."""
from pathlib import Path
import shutil,sys,os,subprocess
tools=Path(__file__).resolve().parent
checks={'Python 3.11+':sys.version_info>=(3,11),
        'tools/py27/tools/python.exe':(tools/'py27/tools/python.exe').is_file(),
        'Wine':bool(shutil.which('wine',path=str(tools/'.wot-local/bin')+os.pathsep+os.environ.get('PATH','')))}
for label,ok in checks.items():print('OK' if ok else 'MISSING',label,flush=True)
if '--index' in sys.argv:
    checks['index']=subprocess.call([sys.executable,str(tools/'wot-index/update.py'),'--check'])==0
sys.exit(0 if all(checks.values()) else 1)
