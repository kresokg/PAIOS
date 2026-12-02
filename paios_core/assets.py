import uuid
from .common import Error, safe, now
from .storage import load, atomic_json
from .workspace import config
from .projects import project

def assets(w):
    p = safe(w,'.paios/assets.json')
    data = load(p) if p.exists() else {'schema':1,'assets':[]}
    if data.get('schema') != 1 or not isinstance(data.get('assets'),list):
        raise Error('Invalid asset registry.')
    return p,data

def asset_register(w,a):
    p,_=project(w,a.name)
    file=safe(p,a.path)
    if not file.is_file() or file == p or '.paios' in file.relative_to(p).parts:
        raise Error('Asset must be an existing regular project file outside .paios/.')
    relative=file.relative_to(p).as_posix()
    index,data=assets(w)
    if any(x['project']==a.name and x['path']==relative for x in data['assets']):
        raise Error('Asset already registered.')
    entry={'id':uuid.uuid4().hex,'project':a.name,'path':relative,'kind':a.kind,'description':a.description or '', 'registered_at':now(),'review_status':'unreviewed'}
    data['assets'].append(entry)
    atomic_json(index,data)
    return {'asset':entry,'message':'Registered reference only; no file copied, published or verified for reuse.'}

def asset_list(w,a):
    config(w)
    _,d=assets(w)
    out=[]
    for item in d['assets']:
        if a.name and item['project']!=a.name:
            continue
        try:
            p,_=project(w,item['project'])
            present=safe(p,item['path']).is_file()
        except Error:
            present=False
        out.append({**item,'file_present':present})
    return {'assets':out}
