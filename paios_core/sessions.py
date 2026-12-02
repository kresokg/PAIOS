import uuid
from .common import Error, now, safe
from .storage import load, atomic_json
from .projects import project

def state(p):
    path = safe(p,'.paios/sessions.json')
    if not path.exists():
        return {'schema':1,'active':None,'history':[]}
    data = load(path)
    if data.get('schema') != 1 or not isinstance(data.get('history'),list) or (data.get('active') is not None and not isinstance(data['active'],dict)):
        raise Error('Invalid session state; restore a backup or repair manually.')
    return data

def session_start(w,a):
    p,_=project(w,a.name)
    s=state(p)
    if s['active'] is not None:
        raise Error('Session already active. Resume it or end it before starting another.')
    if not a.objective.strip():
        raise Error('Objective cannot be empty.')
    s['active']={'id':uuid.uuid4().hex,'started_at':now(),'objective':a.objective.strip()}
    atomic_json(safe(p,'.paios/sessions.json'),s)
    return {'project':a.name,'active':s['active']}

def session_end(w,a):
    p,_=project(w,a.name)
    s=state(p)
    if not s['active']:
        raise Error('No active session. Start one first.')
    if not a.summary.strip() or not a.next.strip():
        raise Error('Summary and next action cannot be empty.')
    record={**s['active'],'ended_at':now(),'summary':a.summary.strip(),'next_action':a.next.strip(),'tests':a.tests,'blockers':a.blockers,'changed_files':a.changed_file}
    s['history'].append(record)
    s['active']=None
    atomic_json(safe(p,'.paios/sessions.json'),s)
    return {'project':a.name,'ended':record}

def session_status(w,a):
    p,_=project(w,a.name)
    s=state(p)
    return {'project':a.name,'active':s['active'],'last_completed':s['history'][-1] if s['history'] else None,'completed_count':len(s['history'])}
