"""Evidence-gated PCVC production pipeline. All mutations use CLI writer lock.
No external execution, publication, payments or automatic approvals.
"""
import hashlib
import uuid
from pathlib import Path
from types import SimpleNamespace
from . import agents, knowledge
from .common import Error, now, safe, slug
from .storage import load, atomic_json
from .workspace import config
from .projects import project

# Template order and gates are intentionally deterministic.
STAGES = {
 'discover': ('research','Document problem, audience, alternatives and actual evidence or evidence gaps.'),
 'learn': ('research','Record relevant learning, reusable knowledge and unanswered questions.'),
 'design': ('architecture','Document requirements, design decisions and acceptance criteria.'),
 'build': ('development','Deliver implementation or prototype; identify changed files and limitations.'),
 'verify': ('testing','Record actual test commands, outcomes, failures and release blockers; do not invent passes.'),
 'document': ('documentation','Provide accurate usage instructions and lessons learned.'),
 'distribute': ('documentation','Prepare reviewed draft/demo/portfolio material; do not publish automatically.'),
 'monetize': ('business','Document customer evidence, pricing assumptions and next validation steps; no automatic sales.'),
 'accumulate': ('documentation','Identify reusable assets, provenance and improvement proposals; use library review separately.'),
}
DIMENSIONS=('learning','software','reuse','portfolio','content','demand','revenue')
WEIGHTS=(1,1,1,1,1,2,2)
MAX_EVIDENCE=12
MAX_BYTES=1024*1024

def catalog(w):
    config(w)
    path=safe(w,'.paios/factory.json')
    c=load(path) if path.exists() else {'schema':1,'ideas':{},'productions':{}}
    if c.get('schema')!=1 or any(not isinstance(c.get(k),dict) for k in ('ideas','productions')):
        raise Error('Invalid factory catalog; restore a trusted backup.')
    return path,c

def get(c,key,i):
    v=c[key].get(slug(i))
    if not v: raise Error('Unknown '+key+' record.')
    return v

def add_idea(w,a):
    path,c=catalog(w); i=slug(a.name)
    if i in c['ideas']: raise Error('Idea already exists.')
    r={'name':i,'objective':agents.text(a.objective),'audience':agents.text(a.audience),'created_at':now(),'evaluations':[]}
    c['ideas'][i]=r; atomic_json(path,c); return r

def evaluate(w,a):
    path,c=catalog(w); i=get(c,'ideas',a.name)
    scores={k:getattr(a,k) for k in DIMENSIONS}
    if any(type(v) is not int or not 1<=v<=5 for v in scores.values()): raise Error('All seven scores must be integers 1–5.')
    r={'scores':scores,'weighted_score':round(sum(scores[k]*v for k,v in zip(DIMENSIONS,WEIGHTS))/sum(WEIGHTS),3),
       'notes':agents.text(a.notes),'at':now(),'basis':'operator estimate; not validated demand or revenue'}
    i['evaluations'].append(r); atomic_json(path,c); return r

def ideas(w,a): return {'ideas':list(catalog(w)[1]['ideas'].values())}

def create(w,a):
    path,c=catalog(w); name=slug(a.name); i=get(c,'ideas',a.idea); project(w,a.project)
    if name in c['productions'] or any(p['project']==a.project for p in c['productions'].values()): raise Error('Production or project already registered in factory.')
    if not i['evaluations']: raise Error('Evaluate the idea before starting production.')
    p={'name':name,'idea':i['name'],'project':a.project,'objective':i['objective'], 'evaluation':i['evaluations'][-1],
       'template':'pcvc-v1','created_at':now(),'stages':{k:{'task_id':None,'review':None} for k in STAGES}}
    c['productions'][name]=p; atomic_json(path,c); return p

def current(p): return next((k for k in STAGES if not p['stages'][k]['review']),None)

def list_productions(w,a):
    _,c=catalog(w)
    return {'productions':[{'name':p['name'],'project':p['project'],'idea':p['idea'],'stage':current(p),
        'reviewed_stages':sum(bool(s['review']) for s in p['stages'].values()),'total_stages':len(STAGES)} for p in c['productions'].values()]}

def show(w,a):
    p=get(catalog(w)[1],'productions',a.name); _,ac=agents.catalog(w)
    stages=[]
    for k,s in p['stages'].items():
        t=ac['tasks'].get(s['task_id']); stages.append({'stage':k,'capability':STAGES[k][0],'acceptance':STAGES[k][1],
            **s,'task_status':t['status'] if t else ('reserved' if s['task_id'] else 'not_delegated')})
    return {**p,'current_stage':current(p),'stages':stages}

def delegate(w,a):
    path,c=catalog(w); p=get(c,'productions',a.name); k=current(p)
    if not k: raise Error('All stages already reviewed.')
    if getattr(a,'stage',None) and a.stage!=k: raise Error('Expected production stage changed; inspect and plan again.')
    s=p['stages'][k]; cap,acceptance=STAGES[k]; _,ac=agents.catalog(w)
    if s['task_id'] and s['task_id'] in ac['tasks']:
        t=agents.get_task(ac,s['task_id']); check_task(p,k,t)
        if a.agent and t['assigned']!=a.agent: raise Error('Task already delegated to another assignment.')
        return {'stage':k,'task':agents.public(t),'existing':True}
    deps=[p['stages'][prev]['task_id'] for prev in STAGES if p['stages'][prev]['review']]
    objective=f"[{k}] {p['objective']}"
    agents.text(objective)
    if a.agent:
        provisional={'project':p['project'],'capability':cap,'assigned':a.agent}
        if not agents.permitted(agents.get_agent(ac,a.agent),provisional): raise Error('Worker lacks stage capability or scope.')
    # Persist reservation BEFORE inserting task. Reinvocation after failure uses same ID.
    # Remember assignment to prevent changes during recovery.
    if s['task_id']:
        if s.get('assigned')!=(a.agent or None): raise Error('Resume delegation with the original assignment.')
    else:
        s['task_id']=uuid.uuid4().hex; s['assigned']=a.agent or None; atomic_json(path,c)
    t=agents.delegate(w,SimpleNamespace(project=p['project'],capability=cap,objective=objective,acceptance=acceptance,agent=a.agent,depends_on=deps), task_id=s['task_id'])
    return {'stage':k,'task':t,'existing':False}

def check_task(p,k,t):
    s=p['stages'][k]
    if (t['id']!=s['task_id'] or t['project']!=p['project'] or t['capability']!=STAGES[k][0] or
        t['objective']!=f"[{k}] {p['objective']}" or t['acceptance']!=STAGES[k][1] or t['assigned']!=s.get('assigned')):
        raise Error('Task does not match the reserved production stage.')

def evidence(w,p,paths):
    root,_=project(w,p['project']); out=[]
    if not paths or len(paths)>MAX_EVIDENCE or len(set(paths))!=len(paths): raise Error('Provide 1–12 distinct evidence file paths.')
    for rel in sorted(paths):
        # Portable relative paths only; no hidden or excluded data.
        if not isinstance(rel,str) or '\\' in rel or ':' in rel or rel!=Path(rel).as_posix() or len(rel)>250:
            raise Error('Use portable project-relative evidence paths.')
        agents.text(rel,250)
        f=safe(root,rel); wr=f.relative_to(w)
        if knowledge.excluded(wr,knowledge.rules(w)) or not knowledge.plain_file(f): raise Error('Evidence file is excluded, missing or unsafe.')
        with f.open('rb') as stream: raw=stream.read(MAX_BYTES+1)
        if not raw or len(raw)>MAX_BYTES: raise Error('Evidence must be a nonempty UTF-8 file up to 1 MiB.')
        try: txt=raw.decode('utf-8')
        except UnicodeDecodeError as e: raise Error('Evidence must be UTF-8 text.') from e
        if '\0' in txt or knowledge.SECRET_TEXT.search(txt): raise Error('Evidence contains binary or potentially sensitive content.')
        out.append({'path':rel,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
    return out

def candidate(w,p,k,paths):
    s=p['stages'][k]; _,ac=agents.catalog(w)
    if not s['task_id']: raise Error('Delegate the current stage first.')
    t=agents.get_task(ac,s['task_id']); check_task(p,k,t)
    if t['status']!='accepted': raise Error('An accepted agent report is required before stage review.')
    submitted=next((x for x in reversed(t['history']) if x['event']=='submitted'),None)
    if not submitted or agents.digest({'id':t['id'],'attempt':t['attempts'],'agent':submitted['agent'],'report':t['report']})!=t.get('report_sha256'):
        raise Error('Accepted task report integrity mismatch.')
    if not t['report'].get('evidence'): raise Error('Accepted task must report evidence.')
    r={'production':p['name'],'project':p['project'],'stage':k,'task_id':t['id'],'report_sha256':t['report_sha256'],
       'evidence':evidence(w,p,paths)}
    return {**r,'sha256':agents.digest(r)}

def inspect(w,a):
    p=get(catalog(w)[1],'productions',a.name); k=current(p)
    if not k: raise Error('Production stages already reviewed.')
    return candidate(w,p,k,a.evidence)

def review(w,a):
    path,c=catalog(w); p=get(c,'productions',a.name); k=current(p)
    if not k: raise Error('Production stages already reviewed.')
    r=candidate(w,p,k,a.evidence)
    if a.sha256!=r['sha256']: raise Error('Review fingerprint mismatch; inspect current evidence first.')
    if a.decision not in ('accept','hold'): raise Error('Invalid stage decision.')
    outcome=getattr(a,'tests_outcome',None)
    if k=='verify' and (not outcome or (a.decision=='accept' and outcome!='passed')):
        raise Error('Verification requires explicit test outcome; only operator-attested passed tests allow acceptance.')
    if k!='verify' and outcome is not None: raise Error('Test outcome is only valid for verify stage.')
    entry={**r,'tests_outcome':outcome,'decision':a.decision,'reviewer':agents.text(a.reviewer,200),'notes':agents.text(a.notes),'at':now()}
    s=p['stages'][k]; s.setdefault('history',[]).append(entry)
    if a.decision=='accept': s['review']=entry
    atomic_json(path,c); return {'stage':k,'review':entry,'next_stage':current(p)}

def rework(w,a):
    path,c=catalog(w); p=get(c,'productions',a.name); k=current(p)
    if not k: raise Error('All stages reviewed; start a new project for a new production.')
    s=p['stages'][k]; _,ac=agents.catalog(w)
    if not s['task_id']: raise Error('No current task to replace.')
    t=ac['tasks'].get(s['task_id'])
    if t:
        check_task(p,k,t)
        if t['status'] not in ('accepted','cancelled','failed','rejected','expired'):
            raise Error('Reconcile or cancel the current task before replacing it; verify external worker effects.')
    s.setdefault('rework_history',[]).append({'task_id':s['task_id'],'status':t['status'] if t else 'reserved','notes':agents.text(a.notes),'at':now()})
    s['task_id']=None; s.pop('assigned',None)
    atomic_json(path,c); return {'stage':k,'rework_history':s['rework_history']}


def report(w,a):
    p=get(catalog(w)[1],'productions',a.name); out=[]
    for k,s in p['stages'].items():
        r=s['review']
        if not r: continue
        try: fresh=candidate(w,p,k,[e['path'] for e in r['evidence']])['sha256']==r['sha256']
        except (Error,OSError,ValueError,KeyError): fresh=False
        out.append({'stage':k,'task_id':r['task_id'],'review_sha256':r['sha256'],'reviewed_at':r['at'],'evidence':r['evidence'],'current_evidence_matches':fresh,'review_notes':r['notes'],'tests_outcome':r.get('tests_outcome')})
    lines=[f"# Production evidence record: {p['name']}", '', f"Project: {p['project']}",f"Idea: {p['idea']}",
           f"Reviewed stages: {len(out)}/{len(STAGES)}",'', 'Draft for human review. Review records are not proof of test success, market demand, publication or revenue.']
    for r in out:
        lines += ['',f"## {r['stage']}",f"Evidence snapshot matches current files/report: {r['current_evidence_matches']}",f"Task: {r['task_id']}",f"Review fingerprint: {r['review_sha256']}", 'Evidence references:']
        lines += [f"- {e['path']} (SHA-256 {e['sha256']})" for e in r['evidence']]
    pillars={'learn':['discover','learn'],'build':['design','build','verify'],'document':['document','accumulate'],'distribute':['distribute'],'monetize':['monetize']}
    reviewed={r['stage'] for r in out}
    progress={name:{'reviewed':sum(k in reviewed for k in keys),'total':len(keys)} for name,keys in pillars.items()}
    return {'production':p['name'],'project':p['project'],'pillar_progress':progress,'complete':current(p) is None,'reviewed_stages':len(out),'total_stages':len(STAGES),
       'current_evidence_matches':bool(out) and all(x['current_evidence_matches'] for x in out),'stages':out,'markdown': '\n'.join(lines)+'\n'}
