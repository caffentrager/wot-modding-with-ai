"""Compare function signatures and referenced names across two indexes."""
import argparse, collections, json, sqlite3
from pathlib import Path

def read(folder):
    path=folder.resolve()/'functions.sqlite'
    if not path.is_file():
        raise SystemExit('functions.sqlite 없음: '+str(folder))
    db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    result=collections.defaultdict(list)
    for path,name,args,refs in db.execute('select path,qualified_name,parameters,names from functions order by path,qualified_name,line'):
        result[path,name].append((args,refs))
    db.close()
    return result

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('before',type=Path)
parser.add_argument('after',type=Path,nargs='?',default=Path(__file__).resolve().parent)
args=parser.parse_args()
old,new=read(args.before),read(args.after)
changes=[]
for k in sorted(old.keys()|new.keys()):
    if old.get(k)==new.get(k):continue
    before=[x[0] for x in old.get(k,[])]
    after=[x[0] for x in new.get(k,[])]
    kind='added' if k not in old else 'removed' if k not in new else 'signature' if before!=after else 'names'
    changes.append(dict(path=k[0],qual=k[1],change=kind,before=before,after=after))
print(json.dumps(dict(total=len(changes),changes=changes),ensure_ascii=False))
