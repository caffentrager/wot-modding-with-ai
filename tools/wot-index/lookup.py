#!/usr/bin/env python3
"""Query one local index. All numeric inputs are relations.nodes IDs."""
import argparse,json,re,sqlite3,zlib
from pathlib import Path

queries={
    'find':'select id,kind,qual,path,line from nodes where instr(lower(qual),lower(?)) order by id',
    'in':'select caller_id,caller,caller_path,line,offset,expression,method from edges where target_id=?',
    'out':'select line,offset,expression,method,possible,target_id,target,target_path from edges where caller_id=? order by offset',
    'symbol':'select caller,offset,line,expression,method,possible,target from sites where leaf=?',
    'candidates':"""select s.offset,s.expression,n.id,n.qual,n.path from sites s join nodes n on n.kind in ('function','class') and (n.qual=s.leaf or substr(n.qual,-length(s.leaf)-1)='.'||s.leaf) where s.caller=? and s.method='name_only' order by s.offset,n.id"""
    }
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('mode',choices=[*queries,'inspect','asm'])
parser.add_argument('value')
parser.add_argument('--mod',help='별도로 구축한 외부 모드 이름')
parser.add_argument('--json',action='store_true')
parser.add_argument('-n',type=int,default=40)
a=parser.parse_args()
base=Path(__file__).resolve().parent

def finish(data,code=0):
    data['index']=a.mod or 'client'
    if a.json or 'rows' not in data:
        print(json.dumps(data,ensure_ascii=False,indent=None if a.json else 2))
    else:
        rows=data['rows']
        if rows:
            print(*rows[0],sep='\t')
            for r in rows:print(*(x if x is not None else '-' for x in r.values()),sep='\t')
        print('총 %d개, 출력 %d개'%(data['total'],len(rows)))
    raise SystemExit(code)

def fail(msg):
    finish({'error':msg},2)

if a.mod:
    if not re.fullmatch('[a-zA-Z0-9_-]+',a.mod):fail('잘못된 모드 이름')
    base=base/'external'/a.mod
if a.n<1 and a.n!=-1:fail('n은 양수 또는 -1')
def uri(name):
    f=base/(name+'.sqlite')
    if not f.is_file():fail('DB 없음. update.py로 이 인덱스를 생성하세요.')
    return f.as_uri()+'?mode=ro'
db=sqlite3.connect(uri('relations'),uri=True)
db.row_factory=sqlite3.Row

def page(sql,value):
    total=db.execute('select count(*) from ('+sql+')',(value,)).fetchone()[0]
    rows=[dict(r) for r in db.execute(sql+' limit ?',(value,a.n))]
    return dict(total=total,rows=rows,truncated=total>len(rows))

if a.mode in ('find','symbol'):
    result=page(queries[a.mode],a.value)
    finish(result,0 if result['total'] else 1)
if a.mode=='inspect' and not a.value.isdecimal():
    hits=page('select id,path,qual,kind,line from nodes where qual=? order by id',a.value)
    if hits['total']!=1:
        hits['error']='정확한 이름을 find로 찾거나 ID를 지정하세요.'
        finish(hits,1)
    key=hits['rows'][0]['id']
else:
    if not a.value.isdecimal():fail('숫자 ID 필요')
    key=int(a.value)
node=db.execute('select id,path,qual,kind,line,function_id from nodes where id=?',(key,)).fetchone()
if not node:fail('ID 없음')
if a.mode=='asm':
    asm=zlib.decompress(db.execute('select asm from nodes where id=?',(key,)).fetchone()[0]).decode()
    if a.json:finish(dict(node=dict(node),assembly=asm))
    print(node['path'],node['qual'])
    print(' line offset opcode                   arg value')
    print(asm)
elif a.mode=='inspect':
    data=dict(node=dict(node),incoming=page(queries['in'],key),outgoing=page(queries['out'],key),
              sha256=db.execute('select sha256 from metadata').fetchone()[0])
    if node['function_id']:
        db.execute('attach ? as catalog',(uri('functions'),))
        r=db.execute('select parameters,names,freevars,cellvars,locals from catalog.functions where rowid=? and path=? and qualified_name=? and line=?',
                     (node['function_id'],node['path'],node['qual'],node['line'])).fetchone()
        if not r:fail('DB 불일치. --force로 재구축하세요.')
        data['function']=dict(r)
    finish(data)
else:
    finish(page(queries[a.mode],key))
