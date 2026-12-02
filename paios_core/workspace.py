from .common import FOLDERS, VERSION, Error, now, safe
from .storage import load, atomic_json

def config(w):
    p = safe(w,'.paios/config.json')
    if not p.is_file():
        raise Error(f'Workspace not initialized: {w}. Run init first.')
    data = load(p)
    if data.get('schema') != 1:
        raise Error('Unsupported workspace schema; back up and migrate before proceeding.')
    return data

def init(w,a):
    p = safe(w,'.paios/config.json')
    existing = p.exists()
    if existing:
        config(w)
    # Preflight before creating folders.
    for name in (*FOLDERS,'.paios'):
        d = safe(w,name)
        if d.exists() and not d.is_dir():
            raise Error(f'Expected directory: {d}')
    w.mkdir(parents=True, exist_ok=True)
    for name in (*FOLDERS,'.paios'):
        safe(w,name).mkdir(exist_ok=True)
    if not existing:
        atomic_json(p,{'schema':1,'created_at':now(),'paios_version':VERSION})
    return {'workspace':str(w),'created':not existing,'folders':list(FOLDERS),'message':'Workspace ready; existing files preserved.'}
