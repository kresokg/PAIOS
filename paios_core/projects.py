from .common import LAYOUTS, Error, slug, safe, now, seed
from .storage import load, atomic_json
from .workspace import config

def project(w, name):
    config(w)
    p = safe(w, f'projects/{slug(name)}')
    meta = load(safe(p,'.paios/project.json'))
    if meta.get('schema') != 1 or meta.get('name') != name:
        raise Error(f'Invalid project metadata: {p}')
    return p, meta

def make_project(w,a,adopt=False):
    config(w)
    name=slug(a.name)
    p=safe(w,f'projects/{name}')
    if adopt and not p.is_dir():
        raise Error('Adopt requires an existing directory directly under workspace/projects/. No files will be moved.')
    if not adopt and p.exists():
        raise Error('Project directory already exists. Use project adopt to register it without moving files.')
    meta_path=safe(p,'.paios/project.json')
    if meta_path.exists():
        raise Error('Project is already registered.')
    if not adopt:
        p.mkdir(parents=True,exist_ok=False)
        for folder in LAYOUTS[a.template]:
            safe(p,folder).mkdir(parents=True,exist_ok=True)
        seed(safe(p,'README.md'),f'# {name}\n\n## Objective\n\n{a.description or "Define the objective and acceptance criteria."}\n\n## Setup and usage\n\nDocument actual requirements as implementation evolves.\n')
        seed(safe(p,'AGENTS.md'), '# Project agent instructions\n\nRead the PAIOS repository AGENTS.md and MASTER_INDEX.md (ask the user for its location if unavailable). Follow native framework conventions, verify changes and respect permission boundaries. Use the project README and CLI context for objectives and session state.\n')
        seed(safe(p,'STATUS.md'),'# Project status\n\nThe CLI keeps session state in `.paios/sessions.json`. Run `session status` or `context` to view it. Record independently verified milestones here if useful.\n')
    # Adoption touches only new metadata, not existing project documents or layout.
    meta={'schema':1,'name':name,'template':'adopted' if adopt else a.template,'description':a.description or '', 'created_at':now(),'origin':'existing' if adopt else 'new'}
    atomic_json(meta_path,meta)
    return {'project':name,'path':str(p),'template':meta['template'],'message':'Registered existing project without moving files.' if adopt else 'Project initialized.'}

def project_list(w,a):
    config(w)
    out=[]
    folder=safe(w,'projects')
    for p in sorted(folder.iterdir(),key=lambda x:x.name):
        if p.is_symlink() or not p.is_dir():
            continue
        try:
            slug(p.name)
            meta=safe(p,'.paios/project.json')
            if meta.is_file():
                _,d=project(w,p.name)
                out.append(d)
        except Error as e:
            out.append({'name':p.name,'error':str(e)})
    return {'projects':out}

def project_show(w,a):
    from .sessions import state
    p,m=project(w,a.name)
    return {'project':m,'path':str(p),'session':state(p).get('active')}
