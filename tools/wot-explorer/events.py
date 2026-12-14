"""Build an offline event browser from a read-only WoT index."""
import base64
import gzip
import json
import re
import sqlite3
import zlib
from collections import defaultdict
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE.parent / 'wot-index/relations.sqlite'
OUT = HERE.parent / '.wot-local/events.html'


def subscriptions(asm):
    ops = [line.split(None, 4) for line in asm.splitlines()]
    for i, op in enumerate(ops):
        if i < 3 or op[2:3] != ['INPLACE_ADD']:
            continue
        if ops[i-1][2] == 'LOAD_ATTR' and ops[i-2][2:] == ['LOAD_FAST', '0', 'self']:
            j, callback = i-3, 'self.' + ops[i-1][-1]
        elif ops[i-1][2] == 'LOAD_GLOBAL':
            j, callback = i-2, ops[i-1][-1]
        else:
            continue
        event = ops[j][-1]
        if (j > 0 and ops[j-1][2] == 'DUP_TOP' and ops[j][2] == 'LOAD_ATTR'
                and re.fullmatch(r'on[A-Z_]\w*', event)):
            yield event, callback, int(op[0])


def collect(db):
    defs = defaultdict(list)
    for path, name, node in db.execute("SELECT path,qual,id FROM nodes WHERE kind='function'"):
        defs[path, name].append(node)
    events = defaultdict(list)
    for path, owner, blob in db.execute("SELECT path,qual,asm FROM nodes WHERE kind='function' ORDER BY id"):
        raw = zlib.decompress(blob)
        if b'INPLACE_ADD' not in raw or b' on' not in raw:
            continue
        for event, cb, line in subscriptions(raw.decode()):
            cls = owner.rpartition('.')[0]
            name = cb
            if cb.startswith('self.') and cls:
                method = cb[5:]
                prefix = '_' + cls.split('.')[-1].lstrip('_') + '__'
                if method.startswith(prefix):
                    method = '__' + method[len(prefix):]
                name = cls + '.' + method
            matches = defs.get((path, name), [])
            events[event].append([name, path, owner, line, matches])
    return events


def build_graph(db):
    calls = defaultdict(list)
    for src, line, expr, dst, method in db.execute(
            'SELECT caller,line,expression,target,method FROM sites ORDER BY caller,offset'):
        calls[src].append([line, dst, expr, method])
    db.execute('ATTACH ? AS catalog', (DB.with_name('functions.sqlite').as_uri() + '?mode=ro',))
    graph = {}
    for i, name, path, line, kind, params, symbols, category in db.execute("""
        SELECT n.id,n.qual,n.path,n.line,n.kind,f.parameters,f.names,f.category
        FROM nodes n LEFT JOIN catalog.functions f ON n.function_id=f.rowid
        AND n.path=f.path AND n.qual=f.qualified_name AND n.line=f.line
        ORDER BY n.id"""):
        row = [name, path, line, calls.get(i, [])]
        if kind == 'function':
            if category is None:
                raise ValueError('Mismatched indexes at node %s' % i)
            row.extend([params or '', symbols or '', category])
        graph[i] = row
    return graph


if __name__ == '__main__':
    with closing(sqlite3.connect(DB.as_uri() + '?mode=ro', uri=True)) as db:
        events = collect(db)
        graph = build_graph(db)
        sha = db.execute('SELECT sha256 FROM metadata').fetchone()[0]
    template = (HERE / 'index.html').read_text(encoding='utf8')
    payload = json.dumps([events, graph], ensure_ascii=False, separators=(',', ':')).encode('utf8')
    data = base64.b64encode(gzip.compress(payload, compresslevel=3, mtime=0)).decode('ascii')
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(template.replace('INDEX_HASH', sha[:12]).replace('EVENT_DATA', data), encoding='utf8')
    print(len(events), 'events,', sum(map(len, events.values())), 'subscriptions', OUT)


