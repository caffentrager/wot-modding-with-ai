import argparse,re,zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def require(condition,message):
    if not condition:raise ValueError(message)

def validate(name,version=None,root=ROOT):
    require(bool(re.fullmatch('[A-Za-z0-9_-]+',name)) and name!='all','모드 이름 오류')
    folder=root/'mods'/name
    meta=ET.parse(folder/'meta.xml').getroot()
    ident=meta.findtext('id','')
    require(bool(re.fullmatch('[A-Za-z0-9_.-]+',ident)),'id 오류')
    require(meta.findtext('version')=='{{VERSION}}','version 자리표시자 오류')
    res=folder/'res'
    files=[p for p in res.rglob('*') if p.is_file()]
    require(files and not any(p.suffix=='.pyc' for p in files),'res 누락 또는 미리 컴파일된 pyc 포함')
    if any(p.suffix=='.py' for p in files):
        require(any((res/'scripts/client/gui/mods').glob('mod_*.py')),'mod_*.py 없음')
    if version is not None:
        require(bool(re.fullmatch('[0-9][A-Za-z0-9_.-]*',version)),'버전 오류')
        archive=root/'dist'/('%s_%s.wotmod'%(ident,version))
        with zipfile.ZipFile(archive) as z:
            expected={'meta.xml'}|{p.relative_to(folder).as_posix()+('c' if p.suffix=='.py' else '') for p in files}
            require(sorted(z.namelist())==sorted(expected),'패키지 항목 불일치')
            require(z.testzip() is None and all(i.compress_type==0 for i in z.infolist()),'ZIP 오류')
            require(z.read('meta.xml')==(folder/'meta.xml').read_bytes().replace(b'{{VERSION}}',version.encode()),'메타데이터 불일치')
            for p in files:
                key=p.relative_to(folder).as_posix()
                if p.suffix=='.py':
                    require(z.read(key+'c').startswith(bytes.fromhex('03f30d0a')),'Python 2.7 바이트코드 오류')
                else:require(z.read(key)==p.read_bytes(),'리소스 불일치')
    return ident

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('--version')
    a=p.parse_args()
    try:print('OK',validate(a.name,a.version))
    except (ValueError,OSError,ET.ParseError,zipfile.BadZipFile) as e:p.error(str(e))
