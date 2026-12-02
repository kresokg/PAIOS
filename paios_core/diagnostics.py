from .common import Error, FOLDERS, ROOT, safe
from .workspace import config
from .assets import assets
from .projects import project_list, project
from .sessions import state

def doctor(w,a):
    checks=[]
    def check(label,fn):
        try:
            ok=bool(fn())
            checks.append({'check':label,'ok':ok})
        except (Error,OSError,KeyError,TypeError,ValueError) as e:
            checks.append({'check':label,'ok':False,'detail':str(e)})
    check('workspace config',lambda:bool(config(w)))
    for folder in FOLDERS:
        check(f'directory {folder}',lambda f=folder:safe(w,f).is_dir())
    check('PAIOS instructions available',lambda:(ROOT/'AGENTS.md').is_file() and (ROOT/'MASTER_INDEX.md').is_file())
    check('asset registry readable',lambda:bool(assets(w)[1]))
    from .library import catalog
    check('library catalog readable',lambda:bool(catalog(w)[1]))
    from .agents import catalog as agent_catalog
    check('orchestration catalog readable',lambda:bool(agent_catalog(w)[1]))
    from .factory import catalog as factory_catalog
    check('factory catalog readable',lambda:bool(factory_catalog(w)[1]))
    try:
        for item in project_list(w,a)['projects']:
            n=item['name']
            check(f'project {n}',lambda n=n:bool(state(project(w,n)[0])))
    except (Error,OSError):
        pass
    return {'workspace':str(w),'ok':all(x['ok'] for x in checks),'checks':checks}
