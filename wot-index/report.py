import csv,sqlite3,zlib
from pathlib import Path
d=sqlite3.connect('file:relations.sqlite?mode=ro',uri=True)
d.execute("attach 'file:functions.sqlite?mode=ro' as catalog")
def scalar(sql):return d.execute(sql).fetchone()[0]
assert scalar('select count(*) from catalog.functions')==scalar("""select count(*) from nodes n join catalog.functions f on n.function_id=f.rowid and n.path=f.path and n.qual=f.qualified_name and n.line=f.line""")
assert scalar("select count(*) from sites s left join nodes n on s.target=n.id where s.target is not null and n.id is null")==0
n=0
for instr,asm in d.execute('select instructions,asm from nodes'):
    body=zlib.decompress(asm)
    assert body.count(b'\n')+1==instr
    n+=sum(row.split(None,3)[2].startswith(b'CALL_FUNCTION') for row in body.split(b'\n'))
assert n==scalar('select count(*) from sites')
with open('linked.csv','w',encoding='utf-8-sig',newline='') as f:
    c=d.execute('select * from edges where target_id is not null order by caller_id,offset')
    w=csv.writer(f);w.writerow([x[0] for x in c.description]);w.writerows(c)
with open('relations.md','w') as f:
    def say(t):print(t,file=f)
    say('# WoT 정적 호출 관계 분석\n')
    say('패키지 SHA-256 '+scalar('select sha256 from metadata')+'\n')
    for title,q in [('코드 객체','count(*) from nodes'),('명령어','sum(instructions) from nodes'),('명시적 호출 지점','count(*) from sites'),('단일 대상 추정','count(*) from sites where target is not null'),('중복 제거한 연결','count(*) from (select distinct caller,target from sites where target is not null)')]:
        say('- %s %s개'%(title,format(scalar('select '+q),',')))
    say('\n## 호출 지점별 분류\n\n|분류|건수|\n|---|---:|')
    for m,c in d.execute('select method,count(*) from sites group by method order by 2 desc'):say('|%s|%s|'%(m,format(c,',')))
    say('\n## 전투·차량·리플레이 카테고리의 호출 예시\n')
    say('이 범주의 함수에서 정적 연결이 확인되는 서로 다른 호출자 수 기준입니다. 실행 횟수와 CPU 부하는 측정하지 않았습니다.\n')
    say('|대상|서로 다른 호출자|경로|\n|---|---:|---|')
    for q,p,c in d.execute("""select t.qual,t.path,count(distinct s.caller) as cnt from sites s join nodes a on s.caller=a.id join catalog.functions f on f.rowid=a.function_id join nodes t on t.id=s.target where f.category='전투·차량·리플레이' and t.kind='function' group by t.id order by cnt desc,t.id limit 15"""):
        say('|%s|%d|%s|'%(q,c,p))
