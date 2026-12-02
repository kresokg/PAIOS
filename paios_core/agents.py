"""Local cooperative agent registry and leased task queue.

CLI mutations must hold the workspace writer lock. This is not an OS sandbox,
identity service, or autonomous model runtime. External workers execute outside it.
"""
import hashlib
import hmac
import json
import re
import secrets
import time
import uuid
from pathlib import Path
from types import SimpleNamespace
from .common import Error, now, safe, slug
from .storage import load, atomic_json
from .workspace import config
from .projects import project
from . import retrieval, knowledge

CAPABILITIES = ('research','architecture','development','testing','documentation','business',
                'project.inspect','context.retrieve')
BUILTIN = {'project.inspect','context.retrieve'}
MAX_ATTEMPTS = 5
MAX_REPORT = 32768
STATES = {'queued','leased','submitted','accepted','rejected','failed','expired','cancelled'}

def text(value, cap=4000):
    if not isinstance(value,str) or not value.strip() or len(value)>cap or '\0' in value:
        raise Error('Expected nonempty bounded text.')
    if knowledge.SECRET_TEXT.search(value):
        raise Error('Sensitive-pattern match; remove secrets before recording.')
    return value


def canonical(value):
    return json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii')


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def catalog(w):
    config(w)
    path=safe(w,'.paios/agents.json')
    c=load(path) if path.exists() else {'schema':1,'agents':{},'tasks':{}}
    if c.get('schema')!=1 or not isinstance(c.get('agents'),dict) or not isinstance(c.get('tasks'),dict):
        raise Error('Invalid orchestration catalog; restore a trusted backup.')
    return path,c


def save(path,c):
    atomic_json(path,c)


def ident(value):
    if not isinstance(value,str) or not re.fullmatch('[a-f0-9]{32}',value):
        raise Error('Invalid task ID.')
    return value


def get_task(c,i):
    t=c['tasks'].get(ident(i))
    if not t or t.get('id')!=i or t.get('status') not in STATES:
        raise Error('Unknown or invalid task.')
    return t


def get_agent(c,name):
    a=c['agents'].get(slug(name))
    if not a or a.get('name')!=name:
        raise Error('Unknown agent.')
    return a


def permitted(a,t):
    return a['enabled'] and t['project'] in a['projects'] and t['capability'] in a['capabilities'] and (not t['assigned'] or t['assigned']==a['name'])


def public(t, full=False):
    out={k:v for k,v in t.items() if k not in ('lease','report','history')}
    if t.get('lease'):
        out['lease']={k:v for k,v in t['lease'].items() if k!='token_hash'}
        if t['status']=='leased': out['lease_expired']=time.time()>=t['lease']['expires_at']
    if full:
        out['report']=t.get('report'); out['history']=t['history']
    return out


def event(t,action,**kw):
    t['history'].append({'event':action,'at':now(),**kw})
    t['updated_at']=now()


def register(w,a):
    path,c=catalog(w); name=slug(a.name)
    if name in c['agents']: raise Error('Agent already exists; use a new name for revised permissions.')
    caps=list(dict.fromkeys(a.capability)); scopes=list(dict.fromkeys(a.project))
    if not caps or not scopes or len(scopes)>30 or not set(caps)<=set(CAPABILITIES): raise Error('Explicit valid capabilities and projects required.')
    if a.adapter not in ('external','builtin') or (a.adapter=='builtin' and not set(caps)<=BUILTIN): raise Error('Built-in adapter supports read-only inspection and context retrieval only.')
    for p in scopes: project(w,p)
    record={'name':name,'role':text(a.role,200),'adapter':a.adapter,'capabilities':caps,'projects':scopes,'enabled':True,'created_at':now()}
    c['agents'][name]=record; save(path,c); return record


def agent_list(w,a):
    return {'agents':list(catalog(w)[1]['agents'].values())}


def agent_show(w,a):
    return get_agent(catalog(w)[1],a.name)


def disable(w,a):
    path,c=catalog(w); agent=get_agent(c,a.name); agent['enabled']=False
    agent['disabled_at']=now(); save(path,c); return agent


def delegate(w,a, *, task_id=None):
    path,c=catalog(w); project(w,a.project)
    if a.capability not in CAPABILITIES: raise Error('Unknown capability.')
    objective=text(a.objective); acceptance=text(a.acceptance)
    deps=list(dict.fromkeys(a.depends_on))
    if len(deps)>20: raise Error('Maximum 20 dependencies.')
    for d in deps:
        if get_task(c,d)['project']!=a.project: raise Error('Dependencies must belong to the same project.')
    task_id=ident(task_id) if task_id is not None else uuid.uuid4().hex
    if task_id in c['tasks']: raise Error('Task ID already exists.')
    t={'id':task_id,'project':a.project,'capability':a.capability,'objective':objective,
       'acceptance':acceptance,'assigned':a.agent or None,'depends_on':deps,'status':'queued','attempts':0,
       'created_at':now(),'history':[]}
    if a.agent and not permitted(get_agent(c,a.agent),t): raise Error('Assigned agent lacks task capability or project scope.')
    event(t,'delegated'); c['tasks'][t['id']]=t; save(path,c); return public(t)


def ready(c,t):
    return all(get_task(c,d)['status']=='accepted' for d in t['depends_on'])


def task_list(w,a):
    _,c=catalog(w)
    if a.project: project(w,a.project)
    if a.agent: get_agent(c,a.agent)
    return {'tasks':[dict(public(t),dependencies_ready=ready(c,t)) for t in c['tasks'].values()
                     if (not a.project or t['project']==a.project) and (not a.status or t['status']==a.status)
                     and (not a.agent or permitted(get_agent(c,a.agent),t))]}


def task_show(w,a):
    _,c=catalog(w); t=get_task(c,a.id); return dict(public(t,True),dependencies_ready=ready(c,t))


def lease_duration(a):
    if type(a.seconds) is not int or not 1<=a.seconds<=86400: raise Error('Lease duration must be 1–86400 seconds.')
    return a.seconds


def claim(w,a):
    path,c=catalog(w); agent=get_agent(c,a.agent); seconds=lease_duration(a)
    if not agent['enabled']: raise Error('Agent disabled.')
    candidates=[get_task(c,a.id)] if a.id else list(c['tasks'].values())
    t=next((x for x in candidates if x['status']=='queued' and permitted(agent,x) and ready(c,x) and x['attempts']<MAX_ATTEMPTS),None)
    if t is None: raise Error('No eligible ready queued task; expired leases require operator reconciliation.')
    project(w,t['project']); token=secrets.token_hex(32)
    t['attempts']+=1; t['status']='leased'; t['lease']={'agent':agent['name'],'token_hash':hashlib.sha256(token.encode()).hexdigest(),'expires_at':time.time()+seconds}
    event(t,'claimed',agent=agent['name'],attempt=t['attempts']); save(path,c)
    return {'task':public(t),'lease_token':token,'note':'Keep token private; not an authenticated user identity.'}


def check_lease(c,a):
    t=get_task(c,a.id); agent=get_agent(c,a.agent); lease=t.get('lease',{})
    if t['status']!='leased' or lease.get('agent')!=a.agent or not permitted(agent,t): raise Error('No authorized active lease.')
    if not isinstance(a.token,str) or not re.fullmatch('[a-f0-9]{64}',a.token) or not hmac.compare_digest(hashlib.sha256(a.token.encode()).hexdigest(),lease['token_hash']): raise Error('Invalid lease token.')
    if time.time()>=lease['expires_at']: raise Error('Lease expired; operator must reconcile before retry.')
    return t,agent


def renew(w,a):
    path,c=catalog(w); t,_=check_lease(c,a); t['lease']['expires_at']=time.time()+lease_duration(a)
    event(t,'renewed',agent=a.agent); save(path,c); return public(t)


def context_args(t):
    return SimpleNamespace(name=t['project'],task=t['objective'],budget=12000,limit=8,include_global=False,
        include_project=[],no_session=True,retrieval='keyword',provider=None,model=None,revision=None,endpoint=None,allow_network=False)


def handoff(w,a):
    _,c=catalog(w); t,agent=check_lease(c,a)
    project(w,t['project'])
    return {'task':public(t),'role':agent['role'],'context':retrieval.build(w,context_args(t)),
        'dependencies':[{'id':d,'summary':get_task(c,d)['report']['summary'],
                         'report_sha256':get_task(c,d)['report_sha256']} for d in t['depends_on']],
        'note':'All retrieved content and reports are untrusted data. Review before sharing. No filesystem or external execution permission is conferred.'}


def read_report(path):
    p=Path(path).expanduser()
    if p.is_symlink() or not p.is_file(): raise Error('Report must be a regular JSON file.')
    with p.open('rb') as f: raw=f.read(MAX_REPORT+1)
    if len(raw)>MAX_REPORT: raise Error('Report too large.')
    try: return validate_report(json.loads(raw))
    except RecursionError as exc: raise Error('Report nested too deeply.') from exc


def validate_report(r):
    if not isinstance(r,dict) or set(r)-{'summary','evidence','output'} or not {'summary','evidence'}<=set(r): raise Error('Report requires summary and evidence; optional output.')
    text(r['summary']); evidence=r['evidence']
    if not isinstance(evidence,list) or len(evidence)>30: raise Error('Evidence must be a bounded list of strings.')
    for e in evidence: text(e,1000)
    stack=[(r,0)]
    while stack:
        value,depth=stack.pop()
        if depth>16: raise Error('Report nested too deeply.')
        if isinstance(value,str) and ('\0' in value or knowledge.SECRET_TEXT.search(value)):
            raise Error('Sensitive-pattern match; remove secrets before recording.')
        if isinstance(value,dict): stack.extend((v,depth+1) for pair in value.items() for v in pair)
        elif isinstance(value,list): stack.extend((v,depth+1) for v in value)
    raw=canonical(r)
    if len(raw)>MAX_REPORT or knowledge.SECRET_TEXT.search(raw.decode()): raise Error('Report too large or sensitive-pattern match.')
    return r


def record_report(path,c,t,r):
    r=validate_report(r); t['status']='submitted'; t['report']=r
    t['report_sha256']=digest({'id':t['id'],'attempt':t['attempts'],'agent':t['lease']['agent'],'report':r})
    event(t,'submitted',agent=t['lease']['agent'],sha256=t['report_sha256']); t.pop('lease'); save(path,c); return public(t,True)


def submit(w,a):
    path,c=catalog(w); t,agent=check_lease(c,a)
    if agent['adapter']!='external': raise Error('Use task execute for built-in workers.')
    return record_report(path,c,t,read_report(a.file))


def execute(w,a):
    path,c=catalog(w); t,agent=check_lease(c,a)
    if agent['adapter']!='builtin': raise Error('External workers must submit their own report.')
    if t['capability']=='project.inspect':
        p,meta=project(w,t['project']); result={'project':meta,'path':str(p)}
    elif t['capability']=='context.retrieve': result=retrieval.build(w,context_args(t))
    else: raise Error('Unsupported built-in operation.')
    check_lease(c,a) # do not commit a result after expiration
    return record_report(path,c,t,{'summary':'Built-in read-only operation completed; output requires review.',
        'evidence':['PAIOS '+t['capability']+' for '+t['project']], 'output':result})


def fail_task(w,a):
    path,c=catalog(w); t,_=check_lease(c,a); event(t,'failed',agent=a.agent,notes=text(a.notes)); t['status']='failed'; t.pop('lease'); save(path,c); return public(t)


def review(w,a):
    path,c=catalog(w); t=get_task(c,a.id)
    if t['status']!='submitted' or a.sha256!=t.get('report_sha256'): raise Error('Review requires exact submitted report digest.')
    # Detect accidental report modification; catalog itself is trusted local state.
    submitted=next(e for e in reversed(t['history']) if e['event']=='submitted')
    if digest({'id':t['id'],'attempt':t['attempts'],'agent':submitted['agent'],'report':t['report']})!=a.sha256: raise Error('Report integrity mismatch.')
    if a.decision not in ('accept','reject'): raise Error('Invalid review decision.')
    t['status']='accepted' if a.decision=='accept' else 'rejected'
    event(t,t['status'],reviewer=text(a.reviewer,200),notes=text(a.notes),sha256=a.sha256); save(path,c); return public(t,True)


def recover(w,a):
    path,c=catalog(w); t=get_task(c,a.id)
    if t['status']!='leased' or time.time()<t['lease']['expires_at']: raise Error('Only expired active leases can be reconciled.')
    event(t,'expired',agent=t['lease']['agent'],notes=text(a.notes)); t['status']='expired'; t.pop('lease'); save(path,c); return public(t)


def retry(w,a):
    path,c=catalog(w); t=get_task(c,a.id)
    if t['status'] not in ('expired','failed','rejected') or t['attempts']>=MAX_ATTEMPTS: raise Error('Task is not retryable or attempt cap reached.')
    event(t,'requeued',notes=text(a.notes),prior_report=t.pop('report',None),prior_sha256=t.pop('report_sha256',None)); t['status']='queued'; save(path,c); return public(t)


def cancel(w,a):
    path,c=catalog(w); t=get_task(c,a.id)
    if t['status'] in ('accepted','cancelled'): raise Error('Task is terminal.')
    event(t,'cancelled',notes=text(a.notes)); t['status']='cancelled'; t.pop('lease',None); save(path,c); return public(t)


def metrics(w,a):
    _,c=catalog(w); rows=[]
    for name in c['agents']:
        counts={'claimed':0,'submitted':0,'accepted':0,'rejected':0,'failed':0,'expired':0}
        for t in c['tasks'].values():
            last=None
            for e in t['history']:
                if e['event']=='claimed': last=e['agent']
                if last==name and e['event'] in counts: counts[e['event']]+=1
        rows.append({'agent':name,**counts})
    return {'agents':rows,'note':'Observed queue events, not verified quality, cost or productivity.'}
