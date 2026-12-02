from .common import VERSION, ROOT, safe
from .projects import project
from .sessions import session_status

def context(w,a):
    p,m=project(w,a.name)
    status=session_status(w,a)
    return {'paios_version':VERSION,'workspace':str(w),'project_path':str(p),'project':m,'session':status,'instruction_files':[str(ROOT/'AGENTS.md'),str(ROOT/'MASTER_INDEX.md'),str(ROOT/'12-runtime/CLI_REFERENCE.md')]+([str(safe(p,'AGENTS.md'))] if safe(p,'AGENTS.md').is_file() else []),'note':'Verify against actual files. Session summaries are user/agent-provided, not independently verified. Do not send sensitive data to an external AI.'}
