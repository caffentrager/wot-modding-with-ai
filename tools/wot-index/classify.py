import collections,csv,hashlib,json,sqlite3,sys,zipfile
from pathlib import Path
from contextlib import ExitStack
def classify(p):
    if p.startswith('res/scripts/'):return 'primary','외부 모드'
    if p.startswith(('scripts/common/Lib/','scripts/common/site-packages/')):
        return 'secondary','라이브러리'
    if '/gui/impl/gen/' in p or '/gui/Scaleform/genConsts/' in p:
        return 'secondary','생성 UI·상수'
    if '/daapi/view/meta/' in p or '/Scaleform/locale/' in p:
        return 'secondary','UI 인터페이스·지역화'
    if any(s in p for s in ('/battle/','/battle_control/','/armor_flashlight/','/AvatarInputHandler/','/vehicles/mechanics/','/veh_mechanics/','/vehicle_systems/')) or p.startswith(('scripts/client/Avatar.', 'scripts/client/Vehicle','scripts/client/ProjectileMover.','scripts/client/BattleReplay.')):
        return 'primary','전투·차량·리플레이'
    if '/gui/' in p:return 'primary','기타 UI·설정'
    if p.startswith('scripts/client/'):return 'primary','기타 클라이언트'
    return 'primary','게임 공통'
pkg=Path(sys.argv[1])
with zipfile.ZipFile(pkg) as z:
    paths={p for p in z.namelist() if p.endswith('.pyc')}
counts=collections.Counter()
cols='tier category path line class_name qualified_name name parameters names freevars cellvars locals'.split()
with ExitStack() as s:
    c=sqlite3.connect('functions.tmp')
    c.execute('drop table if exists functions')
    c.execute('create table functions ('+', '.join(k+(' integer' if k=='line' else ' text') for k in cols)+')')
    writers={}
    for tier in ('primary','secondary'):
        w=csv.writer(s.enter_context(open(tier+'.csv','w',newline='',encoding='utf-8-sig')))
        writers[tier]=w
        w.writerow(cols)
    for row in open('raw.jsonl'):
        data=json.loads(row)
        assert data[0] in paths and data[3].split('.')[-1]==data[4]
        tier,reason=classify(data[0])
        counts[tier,reason]+=1
        record=[tier,reason]+data[:5]+[', '.join(x) for x in data[5:]]
        writers[tier].writerow(record)
        c.execute('insert into functions values (?,?,?,?,?,?,?,?,?,?,?,?)',record)
    for field in ('name','path','class_name','category'):
        c.execute('create index idx_'+field+' on functions('+field+')')
    c.commit()
    assert c.execute('pragma integrity_check').fetchone()==('ok',)
    c.close()
Path('functions.tmp').replace('functions.sqlite')
with pkg.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
summary=['# 로컬 함수 분류','',f'분석한 pyc 파일 {len(paths):,}개 · 이름 있는 함수 {sum(counts.values()):,}개','',f'패키지 SHA-256 `{digest}`','']
for t in ('primary','secondary'):
    summary.extend(['## '+t+' · '+format(sum(v for (k,_),v in counts.items() if k==t),',')+'개',''])
    summary.extend('- '+r+' '+format(v,',')+'개' for (k,r),v in counts.most_common() if k==t)
    summary.append('')
Path('summary.md').write_text('\n'.join(summary))
with sqlite3.connect('functions.sqlite') as db:
    db.execute('create table classes(path text,line integer,qualified_name text,names text)')
    for entry in open('classes.jsonl'):
        p,l,q,ns=json.loads(entry)
        db.execute('insert into classes values(?,?,?,?)',(p,l,q,', '.join(ns)))
    db.execute('create index idx_class on classes(qualified_name)')
    n=db.execute('select count(*) from classes').fetchone()[0]
    with open('summary.md','a') as f: print('\n클래스 정의 {:,}개는 별도 classes 테이블에 보관했습니다.'.format(n),file=f)
    with open('battle.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(cols)
        w.writerows(db.execute("select * from functions where category='전투·차량·리플레이'"))
    csv.field_size_limit(10000000)
    for t in ('primary','secondary','battle'):
        with open(t+'.csv',encoding='utf-8-sig') as f:
            assert sum(1 for _ in csv.reader(f))-1==sum(v for (k,r),v in counts.items() if k==t or (t=='battle' and r=='전투·차량·리플레이'))
    assert db.execute('pragma integrity_check').fetchone()==('ok',)
