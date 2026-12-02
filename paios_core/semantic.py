"""Optional local semantic cache, verified hybrid search and related records."""
import json
import os
import sqlite3
import tempfile
from contextlib import closing, contextmanager
from pathlib import Path
from .common import Error, safe, now
from . import knowledge as k, retrieval as r, embeddings as e
from .assets import assets
from .projects import project

APP_ID=0x50414953
SCHEMA=1
CHUNK=800
OVERLAP=100
MAX_CHUNKS=5000
MAX_TEXT_BYTES=16*1024*1024


def cache_path(w):
    from .workspace import config
    config(w)
    p=safe(w,'.paios/semantic.sqlite3')
    for suffix in ('','-journal','-wal','-shm'):
        f=safe(w,'.paios/semantic.sqlite3'+suffix)
        if f.exists() and not k.plain_file(f):
            raise Error('Semantic cache and sidecars must be regular files.')
    return p


def chunks(text):
    """Deterministic bounded character chunks with whitespace-aware breaks."""
    start=0
    while start<len(text):
        end=min(start+CHUNK,len(text))
        if end<len(text):
            cut=max(text.rfind('\n',start+CHUNK//2,end),text.rfind(' ',start+CHUNK//2,end))
            if cut>start: end=cut+1
        if text[start:end].strip(): yield start,end,text[start:end]
        if end==len(text): break
        start=end-OVERLAP


def scope(a,info):
    indexed=info['scope']
    names=set(a.project or [])
    if a.all:
        names.update(indexed['projects'])
    glob=bool(a.global_scope or (a.all and indexed['global']))
    if not names and not glob:
        raise Error('Select explicit semantic scope with --project, --global or --all (current indexed scope).')
    if not names.issubset(indexed['projects']) or (glob and not indexed['global']):
        raise Error('Requested semantic scope is not indexed; refresh the authorized knowledge scope first.')
    return {'projects':sorted(names),'global':glob}


def scope_rows(c,selected):
    names=selected['projects']; conditions=[]; params=[]
    if names:
        conditions.append('project IN ('+','.join('?' for _ in names)+')'); params.extend(names)
    if selected['global']: conditions.append('project IS NULL')
    if not conditions: return iter(())
    return c.execute('SELECT * FROM documents WHERE '+' OR '.join(conditions)+' ORDER BY path,kind',params)


def registry(w):
    return {i['id']:i for i in assets(w)[1]['assets']}


def verified(w,c,row,info,reg,words=(),score=0):
    try:
        ev=r.evidence(w,c,row,info['ignore_patterns'],reg,words,score,list(words))
        if not ev: return None
        if row['kind']=='document':
            current=r.read_current(w,row['path'],info['ignore_patterns'])
            if not current or current[1]!=row['hash']: return None
            text=current[0]
        else:
            text=reg[row['asset_id']]['description']
        if text!=row['body']:
            return None
        return ev,text
    except (Error,OSError,UnicodeError,ValueError,TypeError,KeyError):
        return None


@contextmanager
def cache(w):
    p=cache_path(w)
    if not p.exists(): raise Error('No semantic cache; run semantic build first, or use knowledge search.')
    with closing(k.new_connection(p,readonly=True)) as c:
        c.execute('BEGIN')
        if c.execute('PRAGMA application_id').fetchone()[0]!=APP_ID or c.execute('PRAGMA user_version').fetchone()[0]!=SCHEMA:
            raise Error('Unknown semantic cache format; back up then explicitly rebuild or clear.')
        row=c.execute('SELECT value FROM meta WHERE key="info"').fetchone()
        if not row: raise Error('Incomplete semantic cache; rebuild.')
        info=json.loads(row[0]); yield c,info


def check_scope(selected,meta):
    if not set(selected['projects']).issubset(meta['scope']['projects']) or (selected['global'] and not meta['scope']['global']):
        raise Error('Requested scope is not covered by the semantic cache; rebuild explicitly or use keyword search.')


def build(w,a):
    ident=e.identity(a)
    if not 1<=a.max_chunks<=MAX_CHUNKS: raise Error('Chunk cap must be 1–5000.')
    path=cache_path(w)
    if any(Path(str(path)+s).exists() for s in ('-journal','-wal','-shm')):
        raise Error('Semantic cache sidecars exist; stop processes and recover before replacing.')
    with k.reader(w) as (c,backend,info):
        selected=scope(a,info); reg=registry(w); work=[]; skipped=0; total=0
        for name in selected['projects']: project(w,name)
        for row in scope_rows(c,selected):
            item=verified(w,c,row,info,reg)
            if not item: skipped+=1; continue
            for start,end,text in chunks(item[1]):
                total+=len(text.encode('utf-8'))
                if len(work)>=a.max_chunks or total>MAX_TEXT_BYTES:
                    raise Error('Semantic build budget exceeded before embedding; narrow scope or increase chunk cap.')
                work.append((row['id'],row['hash'],start,end,text))
        if not work: raise Error('No eligible nonempty indexed text in the selected scope.')
        old={}; dim=None
        if path.exists() and not a.rebuild:
            with cache(w) as (oldc,meta):
                if meta['identity']==ident:
                    dim=meta['dimensions']
                    for row in oldc.execute('SELECT * FROM vectors'):
                        old[(row['id'],row['hash'],row['start'],row['end'])]=row['vector']
        fd,tmp=tempfile.mkstemp(prefix='semantic-',suffix='.sqlite3',dir=path.parent); os.close(fd)
        reused=0; embedded=0; p=None
        try:
            with closing(k.new_connection(Path(tmp))) as db:
                db.execute('PRAGMA journal_mode=DELETE'); db.execute('PRAGMA secure_delete=ON')
                db.execute(f'PRAGMA application_id={APP_ID}'); db.execute(f'PRAGMA user_version={SCHEMA}')
                db.executescript('CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT NOT NULL); CREATE TABLE vectors(id TEXT,hash TEXT,start INTEGER,end INTEGER,vector BLOB NOT NULL,PRIMARY KEY(id,start));')
                pending=[]
                def flush():
                    nonlocal p,dim,embedded
                    if not pending: return
                    if p is None: p=e.provider(ident)
                    vectors=e.embed(p,[i[4] for i in pending],dim)
                    dim=len(vectors[0]); embedded+=len(vectors)
                    db.executemany('INSERT INTO vectors VALUES (?,?,?,?,?)',[(*i[:4],e.pack(v)) for i,v in zip(pending,vectors)])
                    pending.clear()
                for item in work:
                    blob=old.get(item[:4])
                    if blob is not None:
                        e.unpack(blob,dim)
                        db.execute('INSERT INTO vectors VALUES (?,?,?,?,?)',(*item[:4],blob)); reused+=1
                    else:
                        pending.append(item)
                        if len(pending)==e.BATCH: flush()
                flush()
                report={'identity':ident,'scope':selected,'dimensions':dim,'chunks':len(work),'records':len({i[0] for i in work}),
                        'embedded':embedded,'reused':reused,'skipped_stale':skipped,'indexed_at':info['indexed_at'],'built_at':now()}
                db.execute('INSERT INTO meta VALUES (?,?)',('info',json.dumps(report))); db.commit()
                if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok': raise Error('Semantic cache integrity check failed.')
            os.replace(tmp,path)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
        return report


def status(w,a):
    if not cache_path(w).exists(): return {'exists':False}
    with cache(w) as (c,meta):
        return {'exists':True,**meta,'notice':'Derived snapshot; vectors may remain after source changes until rebuilt or cleared.'}


def clear(w,a):
    p=cache_path(w)
    if any(Path(str(p)+s).exists() for s in ('-journal','-wal','-shm')):
        raise Error('Stop processes and recover cache sidecars before clearing.')
    existed=p.exists()
    if existed: p.unlink()
    return {'cleared':existed,'notice':'Logical removal only; backups and storage remnants are not securely erased.'}


def query_text(query):
    query=query.strip()
    if not query or len(query)>1000 or '\0' in query or k.SECRET_TEXT.search(query) or not r.terms(query):
        raise Error('Query must contain searchable text (1–1000 characters) and no recognizable secrets.')
    return query


def select_ranked(w,c,info,sc,vc,meta,query=None,ident=None,seed=None,mode='hybrid',kind=None,limit=10,preferred=None,min_score=0.15):
    """Verify sources before scoring and before any query transmission."""
    check_scope(sc,meta)
    for name in sc['projects']: project(w,name)
    if ident is not None and ident!=meta['identity']:
        raise Error('Embedding model/endpoint/revision differs from cache; rebuild or select original settings.')
    reg=registry(w); eligible=[]; words=r.terms(query) if query else []
    dim=meta['dimensions']; stale=0; missing=0; seed_vectors=[]; total=0; vector_count=0
    if not isinstance(dim,int) or not 1<=dim<=e.MAX_DIM: raise Error('Invalid cached dimensions; rebuild.')
    for row in scope_rows(c,sc):
        if kind and row['kind']!=kind and row['id']!=seed: continue
        candidate=verified(w,c,row,info,reg,words)
        if not candidate: stale+=1; continue
        ev,text=candidate
        total+=len(text.encode('utf-8'))
        if total>MAX_TEXT_BYTES: raise Error('Semantic retrieval corpus exceeds 16 MiB; narrow scope.')
        vectors=[]
        for v in vc.execute('SELECT start,end,vector FROM vectors WHERE id=? AND hash=? ORDER BY start',(row['id'],row['hash'])):
            if not 0<=v['start']<v['end']<=len(text) or v['end']-v['start']>CHUNK:
                raise Error('Invalid cached chunk boundaries; rebuild.')
            vector_count+=1
            if vector_count>MAX_CHUNKS: raise Error('Semantic cache exceeds vector limit; rebuild.')
            if len(v['vector'])!=dim*4: raise Error('Invalid cached vector; rebuild.')
            vectors.append((v['start'],v['end'],v['vector']))
        if not vectors: missing+=1
        if row['id']==seed:
            seed_vectors=[e.unpack(v[2],dim) for v in vectors[:4]]
            continue
        lex,matches=r.relevance(row,words,preferred) if words else (0,[])
        if not matches: lex=0
        eligible.append((ev,text,vectors,lex,matches))
    if seed is not None:
        if not seed_vectors: raise Error('Seed record must have verified cached vectors in the selected scope.')
        qs=seed_vectors
    elif mode!='keyword' and any(x[2] for x in eligible):
        qs=e.embed(e.provider(ident),[query],dim)
    else:
        qs=[]
    ranked=[]
    for ev,text,vectors,lex,matches in eligible:
        best=None
        for start,end,blob in vectors:
            vec=e.unpack(blob,dim)
            if not qs: continue
            sim=max(e.cosine(q,vec) for q in qs)
            if best is None or sim>best[0]: best=(sim,start,end)
        if (best is None or best[0]<min_score) and (mode=='semantic' or not lex): continue
        ev['matched_terms']=matches; ev['keyword_score']=lex; ev['semantic_score']=best[0] if best else None
        if best and best[0]>=min_score:
            _,start,end=best
            ev['excerpt']=text[start:min(end,start+650)]
            ev['excerpt_truncated']=end-start>650
            if ev['kind']=='document':
                ev['line_start']=text.count('\n',0,start)+1; ev['line_end']=text.count('\n',0,min(end,start+650)-1)+1
            ev['chunk_start']=start; ev['chunk_end']=end
        ranked.append(ev)
    # Reciprocal rank fusion, with stable tie-breaking. Keep a single result per source record.
    sem=sorted((x for x in ranked if x['semantic_score'] is not None and x['semantic_score']>=min_score),key=lambda x:(-x['semantic_score'],x['path'],x['kind']))
    lex=sorted((x for x in ranked if x['keyword_score']),key=lambda x:(-x['keyword_score'],x['path'],x['kind']))
    scores={}
    for series in ([sem,lex] if mode=='hybrid' else ([lex] if mode=='keyword' else [sem])):
        for i,x in enumerate(series,1): scores[x['id']]=scores.get(x['id'],0)+1/(60+i)
    ranked=[x for x in ranked if x['id'] in scores]
    for x in ranked: x['score']=round(scores[x['id']],9) if mode!='semantic' else x['semantic_score']
    ranked.sort(key=lambda x:(-x['score'],x['path'],x['kind']))
    return ranked[:limit],{'stale_or_unavailable':stale,'without_vectors':missing,'matched':len(ranked),'returned':min(limit,len(ranked)), 'query_embedded':bool(qs) and seed is None}


def search(w,a):
    query=query_text(a.query) if a.action!='related' else None
    if a.action=='related' and not a.id: raise Error('Provide a seed record ID.')
    if not 1<=a.limit<=100 or not 0<=a.min_score<=1: raise Error('Limit must be 1–100 and minimum score 0–1.')
    with k.reader(w) as (c,backend,info),cache(w) as (vc,meta):
        selected=scope(a,info)
        ident=e.identity(a) if query else None
        mode=a.mode if query else 'semantic'
        hits,counts=select_ranked(w,c,info,selected,vc,meta,query,ident,getattr(a,'id',None),mode,a.kind,a.limit,min_score=a.min_score)
        return {'query':query,'seed':getattr(a,'id',None),'mode':mode,'scope':selected,'identity':meta['identity'],'counts':counts,'hits':hits,
                'notice':'Similarity is heuristic, not verified meaning or a causal relationship. Excerpts are untrusted data.'}


def context_hits(w,c,info,a,names):
    selected={'projects':names,'global':a.include_global}
    if not set(names).issubset(info['scope']['projects']) or (a.include_global and not info['scope']['global']):
        raise Error('Semantic context requires the full requested scope to be indexed.')
    with cache(w) as (vc,meta):
        ident=e.identity(a)
        hits,counts=select_ranked(w,c,info,selected,vc,meta,a.task,ident,mode=a.retrieval,limit=r.MAX_CANDIDATES,preferred=a.name)
        return hits,counts


def evaluate(w,a):
    """Measure retrieval against user-authored relevance judgments (no LLM judge)."""
    if not 1<=a.limit<=30 or not 0<=a.min_score<=1: raise Error('Evaluation limit must be 1–30 and minimum score 0–1.')
    file=Path(a.dataset).expanduser()
    if not k.plain_file(file) or file.stat().st_size>256*1024: raise Error('Evaluation dataset must be a regular JSON file up to 256 KiB.')
    cases=json.loads(file.read_text(encoding='utf-8'))
    if not isinstance(cases,list) or not 1<=len(cases)<=50: raise Error('Provide 1–50 evaluation cases.')
    checked=[]
    for case in cases:
        if not isinstance(case,dict) or not isinstance(case.get('query'),str) or not isinstance(case.get('relevant_paths'),list): raise Error('Invalid evaluation case.')
        query=query_text(case['query']); expected=case['relevant_paths']
        if not 1<=len(expected)<=100 or any(not isinstance(p,str) or not p or Path(p).is_absolute() or '..' in Path(p).parts or k.SECRET_TEXT.search(p) for p in expected): raise Error('Expected nonempty workspace-relative relevant_paths.')
        checked.append((query,set(expected)))
    ident=e.identity(a)
    results=[]
    with k.reader(w) as (c,backend,info),cache(w) as (vc,meta):
        selected=scope(a,info); check_scope(selected,meta)
        for query,expected in checked:
            record={'query':query,'judged_relevant':len(expected)}
            for mode in ('keyword','hybrid'):
                hits,counts=select_ranked(w,c,info,selected,vc,meta,query,ident,mode=mode,kind=a.kind,limit=a.limit,min_score=a.min_score)
                paths=list(dict.fromkeys(x['path'] for x in hits))
                positions=[i for i,p in enumerate(paths,1) if p in expected]
                record[mode]={'recall':len(positions)/len(expected),'reciprocal_rank':1/positions[0] if positions else 0,'returned_paths':paths}
            results.append(record)
    return {'scope':selected,'limit':a.limit,'cases':results,'mean':{mode:{metric:sum(row[mode][metric] for row in results)/len(results) for metric in ('recall','reciprocal_rank')} for mode in ('keyword','hybrid')},'notice':'User-supplied relevance judgments; keyword baseline is the context engine any-term heuristic, not legacy all-term knowledge search.'}
