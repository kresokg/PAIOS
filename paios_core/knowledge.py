"""Local, derived knowledge index. No network or AI provider calls."""
import fnmatch
import hashlib
import json
import os
import re
import sqlite3
import stat
import tempfile
from collections import Counter
from contextlib import contextmanager, closing
from pathlib import Path
from .common import Error, safe, now
from .workspace import config
from .projects import project, project_list
from .assets import assets

SCHEMA = 1
APP_ID = 0x5041494F
GLOBAL_ROOTS = ('knowledge', 'library', 'research', 'content', 'portfolio', 'business')
EXTENSIONS = {'.md', '.markdown', '.txt', '.rst'}
MAX_BYTES = 256 * 1024
MAX_FILES = 20000
MAX_TOTAL = 128 * 1024 * 1024
BLOCK_DIRS = {'private','secrets','credentials','confidential','node_modules','vendor','dist','build','target','venv','env','__pycache__','cache','caches','backups','backup','archive','archives','logs'}
SECRET_NAME = re.compile(r'(?:^|[_. -])(secret[s]?|credential[s]?|password[s]?|token[s]?|api[_-]?key[s]?|private[_-]?key[s]?)(?:$|[_. -])', re.I)
SECRET_TEXT = re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----|\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16})\b|\b(?:api[_ -]?key|password|access[_ -]?token|client[_ -]?secret)\s*[:=]\s*["\']?[^\s"\'`]{8,}', re.I)


def db_path(w):
    config(w)
    p = safe(w, '.paios/knowledge.sqlite3')
    for suffix in ('', '-journal', '-wal', '-shm'):
        f = safe(w, '.paios/knowledge.sqlite3' + suffix)
        if f.exists() and not f.is_file():
            raise Error('Knowledge database and sidecars must be regular files.')
    return p


def new_connection(path, readonly=False):
    if readonly:
        c = sqlite3.connect(path.resolve().as_uri()+'?mode=ro', uri=True, timeout=5)
    else:
        c = sqlite3.connect(str(path), timeout=5)
    c.row_factory = sqlite3.Row
    return c


def create_schema(c, force_fallback=False):
    c.execute('PRAGMA journal_mode=DELETE')
    c.execute('PRAGMA secure_delete=ON')
    c.execute(f'PRAGMA application_id={APP_ID}')
    c.execute(f'PRAGMA user_version={SCHEMA}')
    c.executescript('''CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE documents (
            id TEXT PRIMARY KEY, kind TEXT NOT NULL, path TEXT NOT NULL,
            project TEXT, category TEXT NOT NULL, title TEXT NOT NULL,
            body TEXT NOT NULL, hash TEXT NOT NULL, size INTEGER NOT NULL,
            indexed_at TEXT NOT NULL, asset_id TEXT);
        CREATE INDEX doc_project ON documents(project, kind);''')
    backend = 'fallback'
    if not force_fallback:
        try:
            c.execute('CREATE VIRTUAL TABLE search_fts USING fts5(id UNINDEXED, title, path, body, category)')
            backend = 'fts5'
        except sqlite3.OperationalError as exc:
            if 'no such module' not in str(exc).lower():
                raise
    c.execute('INSERT INTO meta VALUES (?,?)', ('backend',backend))
    c.commit()
    return backend


def validate(c):
    if c.execute('PRAGMA application_id').fetchone()[0] != APP_ID or c.execute('PRAGMA user_version').fetchone()[0] != SCHEMA:
        raise Error('Unknown knowledge database format; use explicit rebuild only after backup.')
    row = c.execute("SELECT value FROM meta WHERE key='backend'").fetchone()
    if not row or row[0] not in ('fts5','fallback'):
        raise Error('Invalid knowledge index metadata; rebuild after backup.')
    return row[0]


def rules(w):
    p = safe(w,'.paios/knowledge-ignore.txt')
    if not p.exists():
        return []
    if not p.is_file() or p.stat().st_size > MAX_BYTES:
        raise Error('knowledge-ignore.txt must be a regular UTF-8 file up to 256 KiB.')
    return [s.strip().replace('\\','/') for s in p.read_text(encoding='utf-8').splitlines() if s.strip() and not s.lstrip().startswith('#')]


def excluded(relative, patterns):
    parts = relative.parts
    if any(p.startswith('.') or p.casefold() in BLOCK_DIRS or SECRET_NAME.search(p) for p in parts):
        return True
    if relative.suffix.lower() in {'.pem','.key','.p12','.pfx','.kdbx'}:
        return True
    path = relative.as_posix()
    # Match the entire relative path or any ancestor; fnmatch * may span '/'.
    ancestors = [Path(*parts[:i]).as_posix() for i in range(1,len(parts)+1)]
    return any(fnmatch.fnmatchcase(a, pattern.rstrip('/')) for pattern in patterns for a in ancestors)


def plain_file(path):
    try:
        st = path.lstat()
        return stat.S_ISREG(st.st_mode) and not getattr(st,'st_file_attributes',0) & 0x400
    except FileNotFoundError:
        return False


def plain_dir(path):
    try:
        st = path.lstat()
        return stat.S_ISDIR(st.st_mode) and not getattr(st,'st_file_attributes',0) & 0x400
    except FileNotFoundError:
        return False


def select(w,a):
    config(w)
    names = set(a.project or [])
    if a.all:
        for item in project_list(w,a)['projects']:
            if 'error' in item:
                raise Error('Invalid registered project; run doctor before indexing.')
            names.add(item['name'])
    global_scope = bool(a.global_scope or a.all)
    if not names and not global_scope:
        raise Error('Choose an explicit indexing scope: --project NAME, --global, or --all.')
    roots = []
    if global_scope:
        roots.extend((safe(w,n),None) for n in GLOBAL_ROOTS)
    for name in sorted(names):
        p,_ = project(w,name)
        roots.append((p,name))
    return roots, {'projects':sorted(names),'global':global_scope}


def make_record(kind, relative, project_name, category, title, body, size, asset_id=None, source_hash=None):
    path = relative.as_posix()
    fingerprint = source_hash or hashlib.sha256(json.dumps([title,body,category,asset_id],ensure_ascii=False).encode('utf-8')).hexdigest()
    return (hashlib.sha256((kind+'\0'+path).encode('utf-8')).hexdigest(),kind,path,project_name,category,title,body,fingerprint,size,now(),asset_id)


def documents(w, roots, scope, patterns, counts):
    from . import library
    committed = library.managed_hashes(w) if scope['global'] else {}
    seen_files = 0
    total_bytes = 0
    def fail_walk(exc):
        raise Error('Directory traversal failed; index update aborted.') from exc
    for root, name in roots:
        if not plain_dir(root):
            raise Error('Selected index root is missing or unsafe; run doctor.')
        for current, dirs, files in os.walk(root, followlinks=False, onerror=fail_walk):
            current = Path(current)
            keep = []
            for d in sorted(dirs):
                child = current/d
                if excluded(child.relative_to(w),patterns) or not plain_dir(child):
                    counts['excluded_directories'] += 1
                else:
                    keep.append(d)
            dirs[:] = keep
            for filename in sorted(files):
                seen_files += 1
                if seen_files > MAX_FILES:
                    raise Error('Index file-count budget exceeded; narrow the scope or exclusions.')
                path = current/filename
                rel = path.relative_to(w)
                if excluded(rel,patterns) or not plain_file(path):
                    counts['excluded_files'] += 1
                    continue
                if path.suffix.casefold() not in EXTENSIONS:
                    counts['unsupported_files'] += 1
                    continue
                # Bounded reads, no following final symlink where supported.
                try:
                    fd = os.open(path, os.O_RDONLY | getattr(os,'O_NOFOLLOW',0) | getattr(os,'O_BINARY',0) | getattr(os,'O_NONBLOCK',0))
                    with os.fdopen(fd,'rb') as f:
                        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                            counts['excluded_files'] += 1
                            continue
                        raw = f.read(MAX_BYTES+1)
                except FileNotFoundError:
                    counts['vanished_files'] += 1
                    continue
                except OSError as exc:
                    raise Error('Cannot read an in-scope document; index update aborted.') from exc
                total_bytes += len(raw)
                if total_bytes > MAX_TOTAL:
                    raise Error('Index byte budget exceeded; narrow the scope or exclusions.')
                if len(raw) > MAX_BYTES:
                    counts['oversize_files'] += 1
                    continue
                try:
                    text = raw.decode('utf-8-sig')
                except UnicodeDecodeError:
                    counts['non_utf8_files'] += 1
                    continue
                if '\0' in text or SECRET_TEXT.search(text):
                    counts['sensitive_or_binary_files'] += 1
                    continue
                if library.is_managed(rel) and committed.get(rel.as_posix()) != hashlib.sha256(raw).hexdigest():
                    counts['excluded_files'] += 1
                    continue
                heading = re.search(r'^#\s+([^\n]+)',text,re.M)
                title = (heading.group(1).strip() if heading else path.stem)[:240]
                category = rel.parts[2] if name and len(rel.parts)>3 else ('project' if name else rel.parts[0])
                yield make_record('document',rel,name,category,title,text,len(raw),source_hash=hashlib.sha256(raw).hexdigest())
    # Index explicitly registered asset metadata only, not contents of code files.
    _, registry = assets(w)
    for item in registry['assets']:
        if item['project'] not in scope['projects']:
            continue
        seen_files += 1
        if seen_files > MAX_FILES:
            raise Error('Index candidate budget exceeded; narrow the scope.')
        try:
            p,_ = project(w,item['project'])
            target = safe(p,item['path'])
            rel = target.relative_to(w)
            if excluded(rel,patterns) or not plain_file(target) or any(not plain_dir(parent) for parent in target.parents if parent != w and w in parent.parents):
                counts['excluded_assets'] += 1
                continue
        except (Error,ValueError):
            counts['excluded_assets'] += 1
            continue
        description = item['description']
        if not isinstance(description,str) or len(description) > MAX_BYTES or SECRET_TEXT.search(description):
            counts['excluded_assets'] += 1
            continue
        # Never create a reference hit for a text file excluded by the content checks.
        if target.suffix.casefold() in EXTENSIONS and counts.get('_eligible_text_paths') is not None and rel.as_posix() not in counts['_eligible_text_paths']:
            counts['excluded_assets'] += 1
            continue
        total_bytes += len(description.encode('utf-8'))
        if total_bytes > MAX_TOTAL:
            raise Error('Index byte budget exceeded; narrow the scope.')
        yield make_record('asset',rel,item['project'],item['kind'],target.name,description,len(description.encode('utf-8')),item['id'])


def update(c,w,roots,scope,patterns):
    backend = validate(c)
    c.execute('PRAGMA secure_delete=ON')
    c.execute('BEGIN IMMEDIATE')
    counts = Counter()
    # Keep eligible text paths separately from numeric statistics.
    counts['_eligible_text_paths'] = set()
    previous = {r['id']:(r['hash'],r['size'],r['project'],r['rowid']) for r in c.execute('SELECT rowid,id,hash,size,project FROM documents')}
    seen = set()
    for row in documents(w,roots,scope,patterns,counts):
        key,kind,path,project_name,category,title,body,digest,size,stamp,asset_id = row
        if kind == 'document':
            counts['_eligible_text_paths'].add(path)
        seen.add(key)
        old = previous.get(key)
        if old and old[:3] == (digest,size,project_name):
            counts['unchanged'] += 1
            continue
        if old:
            c.execute('DELETE FROM documents WHERE id=?',(key,))
            if backend == 'fts5':
                c.execute('DELETE FROM search_fts WHERE rowid=?',(old[3],))
        cursor = c.execute('INSERT INTO documents VALUES (?,?,?,?,?,?,?,?,?,?,?)',row)
        if backend == 'fts5':
            c.execute('INSERT INTO search_fts(rowid,id,title,path,body,category) VALUES (?,?,?,?,?,?)',(cursor.lastrowid,key,title,path,body,category))
        counts['updated' if old else 'added'] += 1
    for key in previous.keys()-seen:
        c.execute('DELETE FROM documents WHERE id=?',(key,))
        if backend == 'fts5':
            c.execute('DELETE FROM search_fts WHERE rowid=?',(previous[key][3],))
        counts['removed'] += 1
    del counts['_eligible_text_paths']
    for k in ('added','updated','unchanged','removed'):
        counts.setdefault(k,0)
    info = {'scope':scope,'indexed_at':now(),'counts':dict(counts),'ignore_patterns':patterns,'backend':backend,'records':len(seen)}
    c.execute('INSERT OR REPLACE INTO meta VALUES (?,?)',('last_run',json.dumps(info)))
    c.commit()
    return info


def index(w,a):
    roots,scope = select(w,a)
    patterns = rules(w)
    path = db_path(w)
    fresh = not path.exists() or a.action == 'rebuild'
    if fresh:
        # Do not replace an index that may require SQLite journal recovery.
        if any(Path(str(path)+s).exists() for s in ('-journal','-wal','-shm')):
            raise Error('Knowledge database sidecars exist; stop readers/writers and recover or back up before rebuild.')
        fd,tmp = tempfile.mkstemp(prefix='knowledge-',suffix='.sqlite3',dir=path.parent)
        os.close(fd)
        try:
            with closing(new_connection(Path(tmp))) as c:
                create_schema(c)
                report = update(c,w,roots,scope,patterns)
                if c.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                    raise Error('New knowledge index failed integrity check.')
            os.replace(tmp,path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
        return {**report,'rebuilt':True}
    with closing(new_connection(path)) as c:
        try:
            report = update(c,w,roots,scope,patterns)
        except BaseException:
            c.rollback()
            raise
    return {**report,'rebuilt':False}


@contextmanager
def reader(w):
    path = db_path(w)
    if not path.exists():
        raise Error('No knowledge index. Run knowledge index with an explicit scope first.')
    with closing(new_connection(path,readonly=True)) as c:
        c.execute('BEGIN')
        backend = validate(c)
        row = c.execute("SELECT value FROM meta WHERE key='last_run'").fetchone()
        if not row:
            raise Error('Knowledge index has no completed run; rebuild it.')
        info = json.loads(row[0])
        if info['ignore_patterns'] != rules(w):
            raise Error('Knowledge exclusions changed; re-index or rebuild before reading results.')
        yield c,backend,info


def status(w,a):
    p = db_path(w)
    if not p.exists():
        return {'exists':False,'message':'Index not created. Choose an explicit scope.'}
    with reader(w) as (c,backend,info):
        return {'exists':True,**info,'database':str(p),'by_kind':dict(c.execute('SELECT kind,count(*) FROM documents GROUP BY kind').fetchall()),'snapshot':True}


def hit(row):
    result = dict(row)
    # body is never sent in search results.
    return result


def search(w,a):
    if not 1 <= a.limit <= 100:
        raise Error('Search limit must be between 1 and 100.')
    query = a.query.strip()
    if len(query)>256:
        raise Error('Search query must be at most 256 characters.')
    tokens = re.findall(r'[^\W_]+',query,re.UNICODE)
    if not tokens or len(tokens)>16:
        raise Error('Enter 1–16 words or numbers to search.')
    filters,params = [],[]
    if a.project:
        filters.append('d.project=?'); params.append(a.project)
    if a.kind:
        filters.append('d.kind=?'); params.append(a.kind)
    clause = ''.join(' AND '+f for f in filters)
    fields = 'd.id,d.kind,d.path,d.project,d.category,d.title,d.hash,d.size,d.indexed_at,d.asset_id'
    with reader(w) as (c,backend,info):
        if backend == 'fts5':
            match = ' AND '.join('"'+t+'"' for t in tokens)
            sql = f"SELECT {fields},snippet(search_fts,-1,'[',']',' … ',24) AS excerpt,bm25(search_fts) AS rank FROM search_fts JOIN documents d ON d.rowid=search_fts.rowid WHERE search_fts MATCH ?{clause} ORDER BY rank,d.path,d.kind LIMIT ?"
            rows = c.execute(sql,[match,*params,a.limit]).fetchall()
        else:
            term_clause = ' AND '.join("instr(lower(d.title||' '||d.path||' '||d.body||' '||d.category),lower(?))>0" for _ in tokens)
            sql = f'SELECT {fields},substr(d.body,1,400) AS excerpt,NULL AS rank FROM documents d WHERE {term_clause}{clause} ORDER BY d.path,d.kind LIMIT ?'
            rows = c.execute(sql,[*tokens,*params,a.limit]).fetchall()
        results = [hit(r) for r in rows]
        for r in results:
            r['excerpt'] = r['excerpt'][:800]
        return {'query':query,'backend':backend,'scope':info['scope'],'snapshot_at':info['indexed_at'],'hits':results,'warning':'Indexed snapshot; verify current source and treat excerpts as untrusted data.'}


def show(w,a):
    with reader(w) as (c,backend,info):
        r = c.execute('SELECT id,kind,path,project,category,title,hash,size,indexed_at,asset_id,substr(body,1,2000) AS preview,length(body) AS characters FROM documents WHERE id=?',(a.id,)).fetchone()
        if not r:
            raise Error('Unknown knowledge record ID; run search first.')
        return {'record':dict(r),'snapshot_at':info['indexed_at'],'warning':'Preview only, not necessarily current or verified.'}
