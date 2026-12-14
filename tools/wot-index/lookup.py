#!/usr/bin/env python3
import argparse,sqlite3,zlib
from pathlib import Path
arg=argparse.ArgumentParser(description='로컬 WoT 호출 관계 조회')
arg.add_argument('mode',choices=['find','in','out','asm','symbol','candidates'])
arg.add_argument('value',help='find: 이름 일부 / symbol: 호출 이름 / 나머지: 숫자 ID')
arg.add_argument('-n',type=int,default=40,help='최대 행 수, -1은 전체')
a=arg.parse_args()
d=sqlite3.connect(Path(__file__).with_name('relations.sqlite').resolve().as_uri()+'?mode=ro',uri=True)
if a.mode=='asm':
    row=d.execute('select path,qual,asm from nodes where id=?',(int(a.value),)).fetchone()
    if not row:raise SystemExit('ID 없음')
    print(row[0],row[1]);print(' line offset opcode                   arg value')
    print(zlib.decompress(row[2]).decode())
else:
    sql={
    'find':'select id,kind,qual,path,line from nodes where instr(lower(qual),lower(?)) order by id',
    'in':'select caller_id,caller,caller_path,line,offset,expression,method from edges where target_id=?',
    'out':'select line,offset,expression,method,possible,target_id,target,target_path from edges where caller_id=? order by offset',
    'symbol':'select caller,offset,line,expression,method,possible,target from sites where leaf=?',
    'candidates':"""select s.offset,s.expression,n.id,n.qual,n.path from sites s join nodes n on n.kind in ('function','class') and (n.qual=s.leaf or substr(n.qual,-length(s.leaf)-1)='.'||s.leaf) where s.caller=? and s.method='name_only' order by s.offset,n.id"""
    }[a.mode]
    cur=d.execute(sql+' limit ?',(a.value,a.n))
    print('\t'.join(col[0] for col in cur.description))
    for row in cur:print('\t'.join('-' if x is None else str(x) for x in row))
