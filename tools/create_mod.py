"""Create a new Python 2.7 mod without replacing existing work."""
import argparse
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def create(name, template, root=ROOT):
    if not re.fullmatch('[a-z][a-z0-9_]{0,47}',name) or name=='all':
        raise ValueError('소문자로 시작하는 영문 소문자, 숫자, 밑줄만 사용하세요. all은 예약어입니다.')
    if template not in ('basic','settings','hotkey','ui'):
        raise ValueError('지원하지 않는 템플릿')
    code=(ROOT/'templates'/(template+'.py.in')).read_text().replace('__MOD__',name)
    dest=root/'mods'/name
    dest.mkdir(exist_ok=False)
    folder=dest/'res/scripts/client/gui/mods'
    folder.mkdir(parents=True)
    (folder/('mod_'+name+'.py')).write_text(code)
    (dest/'meta.xml').write_text('<root>\n  <id>local.%s</id>\n  <version>{{VERSION}}</version>\n  <name>%s</name>\n  <description>%s example</description>\n</root>\n'%(name,name,template))
    return dest

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--template',default='basic',choices=['basic','settings','hotkey','ui'])
    a=p.parse_args()
    try: print(create(a.name,a.template))
    except (ValueError,OSError) as e:p.error(str(e))
