"""Reviewed, versioned cross-project library; no execution or network access."""
import hashlib
import os
import re
import stat
import uuid
from pathlib import Path
from .common import Error, now, safe, slug, RESERVED
from .storage import load, atomic_json
from .workspace import config
from .projects import project
from .assets import assets
from . import knowledge as k

ROOT = 'library/promoted'
CATALOG = '.paios/library.json'
EXTENSIONS = k.EXTENSIONS | {'.py','.js','.ts','.jsx','.tsx','.css','.html','.json','.yaml','.yml','.toml','.sql','.sh','.ps1','.go','.rs','.java','.c','.h','.cpp','.php','.rb','.svg','.csv'}
MAX_ITEMS = 10000


def catalog(w):
    config(w)
    p = safe(w,CATALOG)
    d = load(p) if p.exists() else {'schema':1,'items':[],'reuse':[]}
    if d.get('schema') != 1 or not isinstance(d.get('items'),list) or not isinstance(d.get('reuse'),list):
        raise Error('Invalid library catalog; restore a backup.')
    ids=set(); versions=set(); hashes=set()
    for i in d['items']:
        if not isinstance(i,dict) or not re.fullmatch('[0-9a-f]{32}',i['id']) or i['id'] in ids:
            raise Error('Invalid or duplicate library ID.')
        name=slug(i['name']); version=i['version']; ext=i['extension']; status=i['status']
        if type(version) is not int or version<1 or (name,version) in versions or ext not in EXTENSIONS or status not in ('proposed','approved','rejected','promoted') or not re.fullmatch('[0-9a-f]{64}',i['sha256']):
            raise Error('Invalid library version metadata.')
        if i['destination'] != destination(name,version,ext): raise Error('Invalid library destination.')
        if status=='promoted':
            if i['sha256'] in hashes: raise Error('Duplicate promoted content in catalog.')
            hashes.add(i['sha256'])
        ids.add(i['id']); versions.add((name,version))
    return p,d


def destination(name,version,ext):
    return f'{ROOT}/{name}/v{version}/artifact{ext}'


def managed_hashes(w):
    """Only committed library versions may be indexed from the managed subtree."""
    return {i['destination']:i['sha256'] for i in catalog(w)[1]['items'] if i['status']=='promoted'}


def is_managed(rel):
    return tuple(rel.parts[:2]) == ('library','promoted')


def text_field(value,label,limit=2000):
    if not isinstance(value,str) or not value.strip() or len(value)>limit or '\0' in value or k.SECRET_TEXT.search(value):
        raise Error(f'{label} must be nonempty, bounded, and free of detected secrets.')
    return value.strip()


def portable_relative(rel):
    rel=Path(rel)
    for part in rel.parts:
        if part.rstrip(' .')!=part or any(c in part for c in '<>:"|?*'+chr(92)) or any(ord(c)<32 for c in part) or part.split('.')[0].casefold() in RESERVED:
            raise Error('Use portable file and directory names.')
    return rel


def read_file(w,rel):
    rel=portable_relative(rel); p=safe(w,rel)
    if k.excluded(rel,k.rules(w)) or p.suffix.lower() not in EXTENSIONS or not k.plain_file(p) or any(not k.plain_dir(parent) for parent in p.parents if parent!=w and w in parent.parents):
        raise Error('Source is excluded, unsupported, missing or unsafe.')
    fd=os.open(p,os.O_RDONLY|getattr(os,'O_NOFOLLOW',0)|getattr(os,'O_NONBLOCK',0)|getattr(os,'O_BINARY',0))
    with os.fdopen(fd,'rb') as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode): raise Error('Source must be a regular file.')
        raw=f.read(k.MAX_BYTES+1)
    if not raw or len(raw)>k.MAX_BYTES: raise Error('Source must contain 1–256 KiB of text.')
    try: text=raw.decode('utf-8-sig')
    except UnicodeDecodeError as exc: raise Error('Source must be UTF-8 text.') from exc
    if '\0' in text or k.SECRET_TEXT.search(text): raise Error('Source contains binary data or detected secrets.')
    return raw,hashlib.sha256(raw).hexdigest()


def registered(w,asset_id):
    entry=next((x for x in assets(w)[1]['assets'] if x['id']==asset_id),None)
    if entry is None: raise Error('Unknown registered asset ID.')
    p,_=project(w,entry['project']); rel=safe(p,entry['path']).relative_to(w).as_posix()
    return entry,rel


def lookup(d,ident):
    i=next((x for x in d['items'] if x['id']==ident),None)
    if i is None: raise Error('Unknown library item ID; use library list.')
    return i


def source_current(w,i):
    entry,rel=registered(w,i['source']['asset_id'])
    if rel!=i['source']['path'] or entry['project']!=i['source']['project'] or entry['kind']!=i['kind']:
        raise Error('Source registration changed; create a new proposal.')
    raw,digest=read_file(w,rel)
    if digest!=i['sha256']: raise Error('Source changed since proposal; create a new proposal.')
    return raw


def promoted_current(w,i):
    if i['status']!='promoted': raise Error('Library version is not promoted.')
    raw,digest=read_file(w,i['destination'])
    if digest!=i['sha256']: raise Error('Promoted file hash mismatch; restore reviewed bytes from backup.')
    return raw


def dependencies(w,d,i):
    # Iterative graph traversal: verify all pinned versions, never execute/install.
    checked={i['id']}; pending=list(i['dependencies'])
    while pending:
        ident=pending.pop()
        if ident in checked: continue
        dep=lookup(d,ident); promoted_current(w,dep); checked.add(ident)
        pending.extend(dep['dependencies'])


def discover(w,a):
    project(w,a.project); _,d=catalog(w); out=[]
    for x in assets(w)[1]['assets']:
        if x['project']!=a.project: continue
        try:
            _,rel=registered(w,x['id']); raw,h=read_file(w,rel)
            duplicates=[i['id'] for i in d['items'] if i['status']=='promoted' and i['sha256']==h]
            out.append({'asset_id':x['id'],'path':rel,'kind':x['kind'],'sha256':h,'bytes':len(raw),'duplicates':duplicates,'status':'candidate' if not duplicates else 'duplicate'})
        except (Error,OSError) as exc:
            out.append({'asset_id':x['id'],'status':'unavailable','reason':str(exc)})
    return {'project':a.project,'candidates':out,'note':'Registered references only; suitability and dependencies require review.'}


def propose(w,a):
    p,d=catalog(w); name=slug(a.name); entry,rel=registered(w,a.asset_id)
    raw,h=read_file(w,rel); ext=Path(rel).suffix.lower()
    description=text_field(a.description,'Description'); license_=text_field(a.license,'License or permission basis',500)
    notes=text_field(a.requirements,'Reuse requirements',2000)
    if len(d['items'])>=MAX_ITEMS: raise Error('Library catalog item limit reached.')
    if any(i['sha256']==h and i['status']!='rejected' for i in d['items']): raise Error('Exact duplicate of an existing pending or promoted version; inspect library list.')
    ids=list(dict.fromkeys(a.depends_on))
    if len(ids)>50: raise Error('Maximum 50 direct dependencies.')
    for ident in ids:
        dep=lookup(d,ident); promoted_current(w,dep); dependencies(w,d,dep)
    version=max((i['version'] for i in d['items'] if i['name']==name),default=0)+1
    i={'id':uuid.uuid4().hex,'name':name,'version':version,'extension':ext,'kind':entry['kind'],'status':'proposed','source':{'asset_id':entry['id'],'project':entry['project'],'path':rel},'sha256':h,'bytes':len(raw),'destination':destination(name,version,ext),'description':description,'license':license_,'requirements':notes,'dependencies':ids,'created_at':now(),'review':None,'promoted_at':None}
    d['items'].append(i); atomic_json(p,d)
    return {'item':i,'message':'Proposal recorded; no file copied. Review source, rights, tests and dependencies.'}


def review(w,a):
    p,d=catalog(w); i=lookup(d,a.id)
    if i['status'] not in ('proposed','approved'): raise Error('Only pending versions can be reviewed or rejected.')
    if a.sha256!=i['sha256']: raise Error('Review must specify the proposal SHA-256 exactly.')
    reviewer=text_field(a.reviewer,'Reviewer',200); notes=text_field(a.notes,'Review notes')
    if a.action=='approve':
        source_current(w,i); dependencies(w,d,i)
        if i['status']!='proposed': raise Error('Already approved.')
    i['status']='approved' if a.action=='approve' else 'rejected'
    i['review']={'reviewer':reviewer,'notes':notes,'sha256':a.sha256,'decision':i['status'],'at':now()}
    atomic_json(p,d); return {'item':i,'message':'Review recorded; reviewer identity and claims are self-reported.'}


def write_copy(w,rel,raw):
    p=safe(w,portable_relative(rel))
    if k.excluded(Path(rel),k.rules(w)) or any(not k.plain_dir(q) for q in p.parents if q!=w and w in q.parents and q.exists()): raise Error('Destination excluded or unsafe.')
    p.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0)|getattr(os,'O_BINARY',0),0o600)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(raw); f.flush(); os.fsync(f.fileno())
    except BaseException:
        p.unlink(missing_ok=True); raise
    return p


def promote(w,a):
    p,d=catalog(w); i=lookup(d,a.id)
    if i['status']!='approved' or i['review']['sha256']!=i['sha256']: raise Error('Explicit matching approval required before promotion.')
    if any(x['status']=='promoted' and x['sha256']==i['sha256'] for x in d['items']): raise Error('Duplicate promoted content.')
    raw=source_current(w,i); dependencies(w,d,i)
    copied=write_copy(w,i['destination'],raw)
    try:
        i['status']='promoted'; i['promoted_at']=now(); atomic_json(p,d)
    except Exception:
        copied.unlink(missing_ok=True); raise
    return {'item':i,'message':'Reviewed bytes copied to global library; source unchanged. Refresh authorized knowledge index explicitly.'}


def list_items(w,a):
    _,d=catalog(w); return {'items':[i for i in d['items'] if (not a.name or i['name']==a.name) and (not a.status or i['status']==a.status)]}


def show(w,a):
    _,d=catalog(w); i=lookup(d,a.id); return {'item':i,'reuse':[r for r in d['reuse'] if r['item_id']==a.id]}


def search(w,a):
    query=text_field(a.query,'Query',500).casefold().split(); _,d=catalog(w)
    if not 1<=a.limit<=100: raise Error('Limit must be 1–100.')
    hits=[]
    for i in d['items']:
        if i['status']!='promoted': continue
        hay=' '.join(str(i[key]) for key in ('name','description','requirements','kind','license')).casefold()
        if not all(q in hay for q in query): continue
        try: promoted_current(w,i); dependencies(w,d,i)
        except (Error,OSError): continue
        hits.append(i)
    hits.sort(key=lambda i:(i['name'],-i['version']))
    return {'items':hits[:a.limit],'total':len(hits),'note':'Metadata search; only current reviewed versions with available pinned dependency closure.'}


def reuse(w,a):
    p,d=catalog(w); i=lookup(d,a.id); raw=promoted_current(w,i); dependencies(w,d,i)
    root,_=project(w,a.project); target=safe(root,a.path); rel=target.relative_to(w).as_posix()
    if target.suffix.lower()!=i['extension'] or target==root: raise Error('Destination must be a new file with the same extension.')
    if len(d['reuse'])>=MAX_ITEMS*10: raise Error('Reuse history limit reached.')
    # Copy only this artifact; dependencies are never installed automatically.
    copied=write_copy(w,rel,raw)
    event={'id':uuid.uuid4().hex,'item_id':i['id'],'name':i['name'],'version':i['version'],'sha256':i['sha256'],'project':a.project,'path':rel,'at':now()}
    try:
        d['reuse'].append(event); atomic_json(p,d)
    except Exception:
        copied.unlink(missing_ok=True); raise
    return {'reuse':event,'dependencies':i['dependencies'],'requirements':i['requirements'],'license':i['license'],'message':'Copied reviewed bytes; no code executed, dependencies not installed. Verify integration and tests.'}


def verify(w,a):
    _,d=catalog(w); expected={i['destination']:i for i in d['items'] if i['status']=='promoted'}; checks=[]
    for rel,i in expected.items():
        try: promoted_current(w,i); dependencies(w,d,i); checks.append({'id':i['id'],'path':rel,'ok':True})
        except (Error,OSError) as exc: checks.append({'id':i['id'],'path':rel,'ok':False,'reason':str(exc)})
    root=safe(w,ROOT); orphans=[]
    if root.exists():
        if not k.plain_dir(root): raise Error('Managed library root is unsafe.')
        for current,dirs,files in os.walk(root,followlinks=False):
            for name in list(dirs):
                f=Path(current)/name
                if not k.plain_dir(f): orphans.append(f.relative_to(w).as_posix()); dirs.remove(name)
            for name in files:
                rel=(Path(current)/name).relative_to(w).as_posix()
                if rel not in expected: orphans.append(rel)
    return {'ok':all(c['ok'] for c in checks) and not orphans,'checks':checks,'orphans':sorted(orphans),'note':'Read-only; no repairs or deletion performed.'}
