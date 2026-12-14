# Read only trusted local CPython 2.7 packages. No module imports from the game.
import sys,zipfile,marshal,types,json,opcode,dis,imp,base64,hashlib
def const(x):
    if isinstance(x,types.CodeType): return '<code %s>' % x.co_name
    s=repr(x)
    return s if len(s)<240 else s[:235]+'...'
def dump(c,scope,top=False):
    name=c.co_name
    kind=('module' if top else 'class' if c.co_names[:2]==('__name__','__module__') else 'anonymous' if name.startswith('<') else 'function')
    q=scope if kind=='module' else scope+[name]
    out.write(json.dumps([path,'.'.join(q) or '<module>',kind,c.co_firstlineno,list(dis.findlinestarts(c)),base64.b64encode(c.co_code),c.co_names,c.co_varnames,c.co_cellvars+c.co_freevars,map(const,c.co_consts)],separators=(',',':'))+'\n')
    for x in c.co_consts:
        if isinstance(x,types.CodeType): dump(x,q)
h=hashlib.sha256()
with open(sys.argv[1],'rb') as f:
    for chunk in iter(lambda:f.read(1048576),''): h.update(chunk)
with zipfile.ZipFile(sys.argv[1]) as z, open('code.tmp','wb') as out:
    out.write(json.dumps([h.hexdigest(),opcode.opname,opcode.hasname,opcode.haslocal,opcode.hasfree,opcode.hasjrel,opcode.hasjabs,opcode.cmp_op,dir(__import__("__builtin__"))])+'\n')
    for path in sorted(z.namelist()):
        if path.endswith('.pyc'):
            data=z.read(path)
            assert data[:4]==imp.get_magic()
            dump(marshal.loads(data[8:]),[],True)
