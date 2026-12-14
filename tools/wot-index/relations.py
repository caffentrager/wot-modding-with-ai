"""Build a separate SQLite database from dump27.py output, without executing game code."""
import base64,collections,json,sqlite3,zlib,re,csv
from pathlib import Path
from collections import defaultdict,Counter
src=open('code.tmp')
digest,ops,named,local,free,relative,absolute,comparisons,builtins27=json.loads(next(src))
assert digest in Path('summary.md').read_text()
cat=sqlite3.connect('file:functions.sqlite?mode=ro',uri=True)
expected={(p,q,l):r for r,p,q,l in cat.execute('select rowid,path,qualified_name,line from functions')}
db=sqlite3.connect('relations.build')
db.executescript('''
pragma journal_mode=off;
pragma synchronous=off;
drop table if exists nodes;
drop table if exists sites;
drop table if exists metadata;
create table metadata(sha256 text);
create table nodes(id integer primary key,path text,qual text,kind text,line int,function_id int, instructions int,asm blob);
create table sites(caller int,offset int,line int,expression text,leaf text,method text,target int,possible int,argc int,kwargs int,op text);
''')
db.execute('insert into metadata values(?)',(digest,))
defs=defaultdict(list)
byname=defaultdict(list)
byfull=defaultdict(list)
imports=defaultdict(dict)
def module(p):
    p=p.removeprefix('res/')
    return '.'.join(p[:-4].split('/')[2:]).removesuffix('.__init__')
def unmangle(s,owner):
    prefix='_'+owner.lstrip('_')+'__'
    return '__'+s[len(prefix):] if s.startswith(prefix) else s

def decode(row):
    p,q,kind,line,lines,encoded,names,vs,closure,constants=row
    b=base64.b64decode(encoded)
    line_at=dict(lines)
    i=ext=0
    targets=set()
    items=[]
    while i<len(b):
        off=i
        line=line_at.get(i,line)
        op=b[i];i+=1
        arg=None;v=''
        if op>=90:
            arg=ext+b[i]+256*b[i+1];i+=2
            ext=arg<<16 if op==145 else 0
            if op in named:v=names[arg]
            elif op in local:v=vs[arg]
            elif op in free:v=closure[arg]
            elif op==100:v=constants[arg]
            elif op==107:v=comparisons[arg]
            elif op in relative or op in absolute:
                dest=arg+i if op in relative else arg
                targets.add(dest);v='-> '+str(dest)
        assert not ops[op].startswith('<'),(p,q,op)
        items.append((off,line,op,arg,v))
    return items,targets

def calls(items,targets,kind,p):
    # No values propagated through joins. Unknown stack operands stay unknown.
    st=[]
    def pop(): return st.pop() if st else '?'
    imp=None
    for off,line,op,a,v in items:
        if off in targets: st.clear()
        if op==108: imp=v
        if kind=='module' and op==90 and imp and prev in (108,109):
            imports[p][v]=imp+'.'+old if prev==109 else (imp if '.' not in imp else imp.split('.')[0])
        prev,old=op,v
        if op in (101,116,124,136):st.append((v,op))
        elif op==106:
            obj=pop()
            st.append(((obj[0] if obj!='?' else '?')+'.'+v,106))
        elif op in (131,140,141,142):
            pos=a&255;kw=a>>8
            n=pos+2*kw+{131:0,140:1,141:1,142:2}[op]
            if n:del st[-n:]
            func=pop()
            expr,origin=func if func!='?' else ('?',None)
            yield off,line,expr,origin,pos,kw,ops[op]
            st.append((expr+'()',0) if expr!='?' else '?')
        elif op in (100,105,135,82):st.append('?')
        elif op in (102,103,104,133,132,134):
            n=a+(1 if op==132 else 2 if op==134 else 0)
            if n:del st[-n:]
            st.append('?')
        elif op==54: del st[-2:]
        elif op in (1,90,97,125,137,94,146,70,71):pop()
        elif op in (95,147):del st[-2:]
        elif op==4:st.append(st[-1] if st else '?')
        elif op in (9,145,120,121,122,87):pass
        elif op in (10,11,12,13,15,68):pop();st.append('?')
        elif ops[op].startswith(('BINARY_','INPLACE_')) or op==107:
            pop();pop();st.append('?')
        elif 30<=op<=33:
            del st[-(1+(op-30).bit_count()):];st.append('?')
        else:st.clear()

pending=[]
counter=Counter()
for idx,s in enumerate(src,1):
    row=json.loads(s)
    p,q,kind,line=row[:4]
    fid=expected.pop((p,q,line)) if kind=='function' else None
    items,targets=decode(row)
    asm='\n'.join('%5d %6d %-24s %s %s'%(ln,off,ops[op],a if a!=None else '',v) for off,ln,op,a,v in items)
    db.execute('insert into nodes values(?,?,?,?,?,?,?,?)',(idx,p,q,kind,line,fid,len(items),zlib.compress(asm.encode(),1)))
    if kind in ('function','class'):
        defs[p,q].append(idx)
        byname[q.split('.')[-1]].append(idx)
        byfull[module(p)+'.'+q].append(idx)
    counter['instructions']+=len(items)
    counter[kind]+=1
    counter['calls']+=sum(op in (131,140,141,142) for _,_,op,_,_ in items)
    for call in calls(items,targets,kind,p):
        pending.append((idx,p,q,*call))
assert not expected and len(pending)==counter['calls']
print(counter,flush=True)
def resolve(p,q,e,origin):
    parts=e.split('.')
    leaf=parts[-1]
    opts=[]
    how='dynamic'
    if origin in (101,116):
        opts=defs.get((p,e),[])
        how='module'
    elif origin==136:
        opts=defs.get((p,q+'.'+e),[]) or defs.get((p,q.rpartition('.')[0]+'.'+e),[])
        how='closure'
    elif len(parts)==2 and parts[0] in ('self','cls'):
        owner=q.rpartition('.')[0]
        leaf=unmangle(leaf,owner.split('.')[-1])
        opts=defs.get((p,owner+'.'+leaf),[])
        how='same_class'
    elif len(parts)==2 and (p,parts[0]) in defs:
        opts=defs.get((p,e),[])
        how='qualified'
    if not opts and parts[0] in imports[p] and origin not in (124,136):
        dest='.'.join([imports[p][parts[0]]]+parts[1:])
        opts=byfull.get(dest,[])
        how='import'
    if opts:
        return leaf,how if len(opts)==1 else 'ambiguous',opts[0] if len(opts)==1 else None,len(opts)
    if origin in (101,116) and e in builtins27 and e not in imports[p]:
        return leaf,"builtin",None,0
    count=len(byname.get(leaf,[]))
    return leaf,('name_only' if count else 'unknown' if e=='?' else 'unmapped'),None,count

for idx,p,q,off,ln,e,origin,pos,kw,op in pending:
    db.execute('insert into sites values(?,?,?,?,?,?,?,?,?,?,?)',(idx,off,ln,e,*resolve(p,q,e,origin),pos,kw,op))
del pending
db.executescript('''
create unique index site_id on sites(caller,offset);
create index inbound on sites(target);
create index symbol on sites(leaf);
create index paths on nodes(path);
create view edges as select a.id caller_id,a.path caller_path,a.qual caller,s.line,s.offset,s.expression,s.method,s.possible,b.id target_id,b.path target_path,b.qual target
from sites s join nodes a on a.id=s.caller left join nodes b on b.id=s.target;
''')
assert db.execute('pragma integrity_check').fetchone()==('ok',)
assert db.execute('select count(*) from edges').fetchone()[0]==counter['calls']
stats=db.execute('select method,count(*) from sites group by method order by 2 desc').fetchall()
print(stats)
print(db.execute('select count(*),count(distinct caller),count(distinct target) from sites where target is not null').fetchone())
db.commit()
db.close()
Path('relations.build').replace('relations.sqlite')
