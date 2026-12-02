"""Local declarative workflow runtime. Called under CLI workspace writer lock for mutations."""
import hashlib
import json
import re
import sqlite3
import uuid
from pathlib import Path
from types import SimpleNamespace
from .common import Error, LAYOUTS, now, safe, slug
from .storage import load, atomic_json
from .workspace import config
from . import projects, sessions, knowledge, retrieval, library, agents, factory

MAX_DEFINITION = 65536
MAX_OUTPUT = 65536
MAX_STEPS = 32
# name: (service, mutates, required args, optional defaults)
ACTIONS = {
    'project.new': (projects.make_project, True, {'name':str}, {'template':'standard','description':''}),
    'project.show': (projects.project_show, False, {'name':str}, {}),
    'session.start': (sessions.session_start, True, {'name':str,'objective':str}, {}),
    'session.end': (sessions.session_end, True, {'name':str,'summary':str,'next':str}, {'tests':'Not reported','blockers':'Not reported','changed_file':[]}),
    'session.status': (sessions.session_status, False, {'name':str}, {}),
    'knowledge.index': (knowledge.index, True, {}, {'project':[],'global_scope':False}),
    'knowledge.status': (knowledge.status, False, {}, {}),
    'context.keyword': (retrieval.build, False, {'name':str,'task':str}, {'budget':12000,'limit':8,'include_global':False,'include_project':[],'no_session':True}),
    'library.discover': (library.discover, False, {'project':str}, {}),
    'library.search': (library.search, False, {'query':str}, {'limit':10}),
    'factory.delegate': (factory.delegate, True, {'name':str,'stage':str}, {'agent':''}),
    'task.delegate': (agents.delegate, True, {'project':str,'capability':str,'objective':str,'acceptance':str}, {'agent':'','depends_on':[]}),
}
TERMINAL = {'succeeded','skipped','operator_completed'}


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def fail(msg):
    raise Error(msg)


def fields(obj, allowed, required=()):
    if not isinstance(obj, dict) or set(obj)-set(allowed) or set(required)-set(obj):
        fail('Invalid object fields; allowed: '+', '.join(allowed))


def unique_list(value):
    return isinstance(value,list) and all(isinstance(v,str) for v in value) and len(set(value))==len(value)


def bounded_string(value, cap=4000):
    return isinstance(value,str) and 0<len(value.strip())<=cap and len(value)<=cap and '\0' not in value


def definition(d):
    fields(d,('schema','name','description','inputs','steps'),('schema','name','steps'))
    if type(d['schema']) is not int or d['schema']!=1: fail('Unsupported workflow schema.')
    slug(d['name'])
    if 'description' in d and not bounded_string(d['description']): fail('Invalid workflow description.')
    inputs=d.get('inputs',[])
    if not unique_list(inputs) or len(inputs)>20: fail('Inputs must be unique names (max 20).')
    for key in inputs: slug(key)
    steps=d['steps']
    if not isinstance(steps,list) or not 1<=len(steps)<=MAX_STEPS: fail('Workflow requires 1–32 steps.')
    previous=set()
    for step in steps:
        fields(step,('id','action','args','needs','approval','retries','when'),('id','action','args'))
        sid=slug(step['id']); action=step['action']
        if sid in previous or action not in ACTIONS: fail('Duplicate step or unsupported action.')
        needs=step.get('needs',[])
        if not unique_list(needs) or not set(needs)<=previous: fail('Dependencies must be distinct earlier steps.')
        _,write,required,optional=ACTIONS[action]
        fields(step['args'],(*required,*optional),required)
        for key,value in step['args'].items():
            if isinstance(value,dict):
                fields(value,('input',),('input',))
                if value['input'] not in inputs: fail('Unknown input reference.')
            else: validate_arg(key,value,required.get(key,type(optional.get(key))))
        approval=step.get('approval',False); retries=step.get('retries',0)
        if type(approval) is not bool or type(retries) is not int or not 0<=retries<=3: fail('Invalid approval or retry policy.')
        if (write and not approval) or (approval and retries): fail('Mutating steps require approval; approved steps cannot automatically retry.')
        if 'when' in step:
            cond=step['when']; fields(cond,('step','field','equals'),('step','field','equals'))
            if cond['step'] not in needs or not bounded_string(cond['field'],80) or type(cond['equals']) not in (str,int,bool,type(None)):
                fail('Condition must reference a direct dependency and a scalar output field.')
            if isinstance(cond['equals'],str) and len(cond['equals'])>4000: fail('Condition value too long.')
        previous.add(sid)
    if len(canonical(d))>MAX_DEFINITION: fail('Workflow definition too large.')
    return d


def validate_arg(key,value,expected):
    if type(value) is not expected: fail('Incorrect argument type: '+key)
    if expected is str and not bounded_string(value): fail('Invalid text argument: '+key)
    if expected is list and (not unique_list(value) or len(value)>20 or any(not bounded_string(v,500) for v in value)): fail('Invalid list argument: '+key)
    if key=='template' and value not in LAYOUTS: fail('Unknown project template.')
    if key=='budget' and not 2048<=value<=65536: fail('Invalid context budget.')
    if key=='limit' and not 1<=value<=30: fail('Invalid result limit.')
    if key in ('name','project','agent') and expected is str: slug(value)
    if key=='stage' and value not in factory.STAGES: fail('Unknown factory stage.')
    if key=='capability' and value not in agents.CAPABILITIES: fail('Unknown agent capability.')
    if key=='depends_on':
        for v in value: agents.ident(v)
    if key in ('project','include_project') and expected is list:
        for v in value: slug(v)


def bind(d,inputs):
    fields(inputs,d.get('inputs',[]),d.get('inputs',[]))
    if len(canonical(inputs))>16384: fail('Workflow inputs too large.')
    out={}
    for s in d['steps']:
        _,_,req,opt=ACTIONS[s['action']]; values=dict(opt)
        for k,v in s['args'].items():
            v=inputs[v['input']] if isinstance(v,dict) else v
            validate_arg(k,v,req.get(k,type(opt.get(k))))
            values[k]=v
        if s['action']=='knowledge.index' and not (values['project'] or values['global_scope']): fail('Index step requires explicit scope.')
        out[s['id']]=values
    return out


def root(w):
    config(w)
    return safe(w,'.paios/workflows')


def defpath(w,name):
    return safe(root(w),f'definitions/{slug(name)}.json')


def runpath(w,ident):
    if not re.fullmatch('[a-f0-9]{32}',ident): fail('Invalid run ID.')
    return safe(root(w),f'runs/{ident}.json')


def register(w,a):
    p=Path(a.file).expanduser()
    if not p.is_file() or p.is_symlink(): fail('Definition must be a regular JSON file.')
    with p.open('rb') as f: raw=f.read(MAX_DEFINITION+1)
    if len(raw)>MAX_DEFINITION: fail('Definition too large.')
    d=definition(json.loads(raw)); dest=defpath(w,d['name'])
    if dest.exists(): fail('Workflow already registered; use a new name for a revised definition.')
    atomic_json(dest,d)
    return {'name':d['name'],'sha256':digest(d),'steps':len(d['steps'])}


def read_definition(w,name):
    d=definition(load(defpath(w,name)))
    if d['name']!=name: fail('Workflow name mismatch.')
    return d


def list_definitions(w,a):
    p=safe(root(w),'definitions')
    return {'workflows':[read_definition(w,x.stem)['name'] for x in sorted(p.glob('*.json')) if not x.is_symlink() and x.is_file()]}


def show(w,a):
    d=read_definition(w,a.name)
    return {'definition':d,'sha256':digest(d)}


def parse_inputs(a):
    return json.loads(a.inputs)


def plan(w,a):
    d=read_definition(w,a.name); values=bind(d,parse_inputs(a))
    return {'name':d['name'],'sha256':digest(d),'dry_run':True,'steps':[{'id':s['id'],'action':s['action'],'args':values[s['id']],'needs':s.get('needs',[]),'when':s.get('when'),'approval':s.get('approval',False),'retries':s.get('retries',0)} for s in d['steps']]}


def save(w,r):
    r['updated_at']=now(); atomic_json(runpath(w,r['id']),r)


def read_run(w,ident):
    r=load(runpath(w,ident)); d=definition(r['definition'])
    if r.get('schema')!=1 or r.get('id')!=ident or digest(d)!=r['definition_sha256'] or bind(d,r['inputs'])!=r['args'] or set(r['steps'])!={s['id'] for s in d['steps']}:
        fail('Invalid run snapshot; restore trusted backup.')
    if r.get('status') not in ('paused','running','waiting_approval','blocked','succeeded','cancelled'):
        fail('Invalid run status.')
    for st in r['steps'].values():
        if not isinstance(st,dict) or st.get('status') not in TERMINAL | {'pending','running','waiting_approval','failed','uncertain'} or type(st.get('attempts')) is not int or st['attempts']<0:
            fail('Invalid persisted step state.')
    return r


def token(r,s):
    return digest({'run':r['id'],'definition':r['definition_sha256'],'step':s['id'],'args':r['args'][s['id']],'attempt':r['steps'][s['id']]['attempts']+1})


def result_summary(r):
    return {'id':r['id'],'workflow':r['definition']['name'],'status':r['status'],'steps':{k:{'status':v['status'],'attempts':v['attempts'],**({'approval_sha256':v['approval_sha256']} if v.get('status')=='waiting_approval' else {}),**({'error':v['error']} if v.get('error') else {})} for k,v in r['steps'].items()}}


def invoke(w,s,args):
    f,_,_,_=ACTIONS[s['action']]
    options=dict(args)
    if s['action']=='knowledge.index': options.update(action='index',all=False)
    if s['action']=='context.keyword': options.update(retrieval='keyword',provider=None,model=None,revision=None,endpoint=None,allow_network=False)
    return f(w,SimpleNamespace(**options))


def advance(w,r,max_steps):
    if not 1<=max_steps<=MAX_STEPS: fail('Step budget must be 1–32.')
    if r['status'] in ('succeeded','cancelled'): return result_summary(r)
    executed=0
    for s in r['definition']['steps']:
        st=r['steps'][s['id']]; status=st['status']; write=ACTIONS[s['action']][1]
        if status in TERMINAL: continue
        if status=='running':
            # Process died after durable intent; never replay an uncertain write.
            st['status']='uncertain' if write else 'failed'
            st['error']='Interrupted attempt; inspect effects before continuing.'
            r['status']='blocked'; save(w,r)
        if st['status'] in ('uncertain','failed'):
            r['status']='blocked'; save(w,r); return result_summary(r)
        if executed>=max_steps:
            r['status']='paused'; save(w,r); return result_summary(r)
        needs=[r['steps'][x]['status'] for x in s.get('needs',[])]
        if any(x not in TERMINAL for x in needs): fail('Unexpected unresolved dependency.')
        if any(x=='skipped' for x in needs):
            st['status']='skipped'; save(w,r); continue
        cond=s.get('when')
        if cond:
            source=r['steps'][cond['step']]
            output=source.get('output')
            if not isinstance(output,dict) or cond['field'] not in output:
                st.update(status='failed',error='Condition source field unavailable; inspect dependency output.')
                r['status']='blocked'; save(w,r); return result_summary(r)
            actual=output[cond['field']]
            if type(actual)!=type(cond['equals']) or actual!=cond['equals']:
                st['status']='skipped'; save(w,r); continue
        if s.get('approval',False) and st.get('approved_sha256')!=token(r,s):
            st.update(status='waiting_approval',approval_sha256=token(r,s)); r['status']='waiting_approval'; save(w,r); return result_summary(r)
        for _ in range(1+s.get('retries',0)):
            st.update(status='running',attempts=st['attempts']+1,started_at=now()); st.pop('error',None)
            r['status']='running'; save(w,r)
            try:
                output=invoke(w,s,r['args'][s['id']]); encoded=canonical(output)
                if len(encoded)>MAX_OUTPUT: output={'omitted':True,'sha256':hashlib.sha256(encoded).hexdigest(),'bytes':len(encoded)}
            except (Error,OSError,ValueError,TypeError,KeyError,sqlite3.Error) as e:
                st.update(status='uncertain' if write else 'failed',error=str(e)[:1000],ended_at=now()); r['status']='blocked'; save(w,r)
                if write or s.get('approval',False): return result_summary(r)
                continue
            st.update(status='succeeded',output=output,ended_at=now()); r['status']='paused'; save(w,r); break
        executed+=1
        if st['status']!='succeeded': return result_summary(r)
    r['status']='succeeded'; save(w,r); return result_summary(r)


def run(w,a):
    if not 1<=a.max_steps<=MAX_STEPS: fail('Step budget must be 1–32.')
    d=read_definition(w,a.name); inputs=parse_inputs(a); args=bind(d,inputs)
    r={'schema':1,'id':uuid.uuid4().hex,'definition':d,'definition_sha256':digest(d),'inputs':inputs,'args':args,'status':'paused','created_at':now(),'steps':{s['id']:{'status':'pending','attempts':0} for s in d['steps']}}
    save(w,r); return advance(w,r,a.max_steps)


def resume(w,a):
    return advance(w,read_run(w,a.id),a.max_steps)


def status(w,a):
    r=read_run(w,a.id)
    return r if a.full else result_summary(r)


def list_runs(w,a):
    p=safe(root(w),'runs'); results=[]
    for f in sorted(p.glob('*.json')):
        if f.is_file() and not f.is_symlink(): results.append(result_summary(read_run(w,f.stem)))
    return {'runs':results}


def approve(w,a):
    r=read_run(w,a.id); st=r['steps'].get(a.step)
    if r['status']!='waiting_approval' or not st or st['status']!='waiting_approval': fail('Step is not awaiting approval.')
    s=next(s for s in r['definition']['steps'] if s['id']==a.step)
    if a.sha256!=token(r,s) or not bounded_string(a.reviewer,200) or not bounded_string(a.notes): fail('Approval requires exact digest, reviewer and notes.')
    st.update(status='pending',approved_sha256=a.sha256,review={'reviewer':a.reviewer,'notes':a.notes,'at':now(),'sha256':a.sha256})
    r['status']='paused'; save(w,r); return result_summary(r)


def cancel(w,a):
    r=read_run(w,a.id)
    if r['status'] in ('succeeded','cancelled'): fail('Run is terminal.')
    if not bounded_string(a.notes): fail('Cancellation requires notes.')
    for s in r['definition']['steps']:
        st=r['steps'][s['id']]
        if st['status']=='running':
            st.update(status='uncertain' if ACTIONS[s['action']][1] else 'failed',error='Interrupted before cancellation; inspect effects.')
    r.update(status='cancelled',cancellation={'notes':a.notes,'at':now()}); save(w,r); return result_summary(r)


def resolve(w,a):
    r=read_run(w,a.id); st=r['steps'].get(a.step)
    if r['status']!='blocked' or not st or st['status'] not in ('failed','uncertain'): fail('Step must be blocked before resolution; resume interrupted runs first.')
    if not bounded_string(a.notes): fail('Resolution requires evidence/notes.')
    st.setdefault('resolutions',[]).append({'decision':a.decision,'notes':a.notes,'at':now(),'prior_error':st.get('error')})
    st.pop('approved_sha256',None); st.pop('error',None)
    st['status']='pending' if a.decision=='retry' else 'operator_completed'
    r['status']='paused'; save(w,r); return result_summary(r)
