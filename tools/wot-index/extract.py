# Python 2.7. Read code objects without importing client modules.
import json, marshal, types, zipfile, sys, imp
def walk(c,scope,classes,top=False):
    name=c.co_name
    if not top:
        if c.co_names[:2] != ('__name__','__module__'):
            assert not c.co_code.endswith('\x52\x53')
            if not name.startswith('<'):
                i=c.co_argcount
                args=list(c.co_varnames[:i])
                for bit,prefix in [(4,'*'),(8,'**')]:
                    if c.co_flags & bit:
                        args.append(prefix+c.co_varnames[i])
                        i+=1
                out.write(json.dumps([path,c.co_firstlineno,'.'.join(classes),'.'.join(scope+[name]),name,args,c.co_names,c.co_freevars,c.co_cellvars,c.co_varnames[i:]],ensure_ascii=True)+'\n')
        else:
            classes=classes+[name]
            cls.write(json.dumps([path,c.co_firstlineno,'.'.join(scope+[name]),c.co_names])+'\n')
        scope=scope+[name]
    for child in c.co_consts:
        if isinstance(child,types.CodeType):
            walk(child,scope,classes)
with zipfile.ZipFile(sys.argv[1]) as z, open('raw.jsonl','wb') as out, open('classes.jsonl','wb') as cls:
    files=0
    for path in sorted(z.namelist()):
        if not path.endswith('.pyc'):continue
        data=z.read(path)
        if data[:4]!=imp.get_magic():raise ValueError(path)
        walk(marshal.loads(data[8:]),[],[],True)
        files+=1
    print files
