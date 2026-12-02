import argparse
import json
import os
import sys
import math
import sqlite3
from pathlib import Path
from contextlib import nullcontext
from .common import VERSION, ROOT, LAYOUTS, FOLDERS, Error, safe
from .workspace import init, config
from .projects import make_project, project_list, project_show
from .sessions import session_start, session_end, session_status
from .assets import asset_register, asset_list
from .context import context
from .diagnostics import doctor
from .locking import workspace_lock
from . import knowledge, retrieval, semantic, library, workflows, agents, factory

def parser():
    p=argparse.ArgumentParser(description='PAIOS: local, documentation-driven project workspace.')
    p.add_argument('--version',action='version',version=VERSION)
    p.add_argument('--workspace',default=os.environ.get('PAIOS_WORKSPACE',str(Path.home()/'workspace')),help='Workspace root (or PAIOS_WORKSPACE).')
    p.add_argument('--json',action='store_true',help='Compact machine-readable JSON output; default is indented JSON.')
    p.add_argument('--lock-timeout', type=float, default=10.0, help='Maximum seconds to wait for a workspace write lock (default 10).')
    sub=p.add_subparsers(dest='command',required=True)
    def cmd(parent,name,func,help):
        x=parent.add_parser(name,help=help); x.set_defaults(func=func); return x
    def group(name):
        return sub.add_parser(name).add_subparsers(dest='action',required=True)
    cmd(sub,'init',init,'Initialize or repair missing workspace directories.')
    cmd(sub,'doctor',doctor,'Check workspace health (read-only).')
    cmd(sub,'config',lambda w,a:{'workspace':str(w),'config':config(w),'paios_home':str(ROOT)},'Show configuration.')
    pr=group('project')
    n=cmd(pr,'new',make_project,'Create a project.'); n.add_argument('name'); n.add_argument('--template',choices=LAYOUTS,default='standard'); n.add_argument('--description')
    n=cmd(pr,'adopt',lambda w,a:make_project(w,a,True),'Register existing directory.'); n.add_argument('name'); n.add_argument('--description')
    cmd(pr,'list',project_list,'List registered projects.')
    cmd(pr,'show',project_show,'Show project metadata.').add_argument('name')
    se=group('session')
    n=cmd(se,'start',session_start,'Start a session.'); n.add_argument('name'); n.add_argument('--objective',required=True)
    n=cmd(se,'end',session_end,'Save handoff and close session.'); n.add_argument('name'); n.add_argument('--summary',required=True); n.add_argument('--next',required=True); n.add_argument('--tests',default='Not reported'); n.add_argument('--blockers',default='Not reported'); n.add_argument('--changed-file',action='append',default=[])
    for name in ('status','resume'):
        cmd(se,name,session_status,'Read session state and latest handoff.').add_argument('name')
    n=cmd(sub,'context',context,'Export current AI handoff or bounded task-specific context.'); n.add_argument('name')
    n.add_argument('--task',help='Assemble task-specific local knowledge context.')
    n.add_argument('--budget',type=int,default=None,help='Maximum compact JSON bytes including newline (default 12000).')
    n.add_argument('--limit',type=int,default=None,help='Maximum evidence records (default 8).')
    n.add_argument('--include-global',action='store_true',help='Include already indexed global knowledge.')
    n.add_argument('--include-project',action='append',default=[],help='Include another already indexed project (repeatable).')
    n.add_argument('--no-session',action='store_true',help='Omit session reports from task context.')
    n.add_argument('--retrieval',choices=['keyword','semantic','hybrid'],default='keyword',help='Optional vector retrieval for task context.')
    def embedding_options(n):
        n.add_argument('--provider',choices=['local','http'])
        n.add_argument('--model',help='Trusted local model directory or HTTP model ID.')
        n.add_argument('--revision',help='User-managed model revision; change when model/config changes.')
        n.add_argument('--endpoint',help='Explicit embeddings endpoint URL.')
        n.add_argument('--allow-network',action='store_true',help='Authorize transmission to the chosen endpoint for this command.')
    embedding_options(n)
    ar=group('asset')
    n=cmd(ar,'register',asset_register,'Register an existing file reference.'); n.add_argument('name'); n.add_argument('path'); n.add_argument('--kind',choices=['code','knowledge','prompt','workflow','template','content','other'],required=True); n.add_argument('--description')
    n=cmd(ar,'list',asset_list,'List asset references.'); n.add_argument('--name')
    kn=group('knowledge')
    for name in ('index','rebuild'):
        n=cmd(kn,name,knowledge.index,'Refresh selected scope, or rebuild derived index from scratch.')
        n.add_argument('--project',action='append',default=[],help='Registered project slug (repeatable).')
        n.add_argument('--global',dest='global_scope',action='store_true',help='Include global knowledge/library/research/content/portfolio/business.')
        n.add_argument('--all',action='store_true',help='Include all registered projects and global roots.')
    cmd(kn,'status',knowledge.status,'Show index scope, counts and last update.')
    n=cmd(kn,'search',knowledge.search,'Search indexed words (all terms required).'); n.add_argument('query'); n.add_argument('--project'); n.add_argument('--kind',choices=['document','asset']); n.add_argument('--limit',type=int,default=10)
    cmd(kn,'show',knowledge.show,'Inspect indexed record and bounded preview.').add_argument('id')
    sm=group('semantic')
    def scope_options(n):
        n.add_argument('--project',action='append',default=[],help='Indexed project slug (repeatable).')
        n.add_argument('--global',dest='global_scope',action='store_true')
        n.add_argument('--all',action='store_true',help='Use all currently indexed projects and global scope.')
    def search_options(n):
        scope_options(n)
        n.add_argument('--kind',choices=['document','asset'])
        n.add_argument('--limit',type=int,default=10)
        n.add_argument('--min-score',type=float,default=0.15,help='Minimum cosine similarity (0–1); keyword matches may also appear in hybrid mode.')
    n=cmd(sm,'build',semantic.build,'Build or refresh optional scoped embedding cache.')
    scope_options(n); embedding_options(n)
    n.add_argument('--max-chunks',type=int,default=1000)
    n.add_argument('--rebuild',action='store_true',help='Ignore previous cache, even if unreadable.')
    cmd(sm,'status',semantic.status,'Inspect semantic cache metadata.')
    cmd(sm,'clear',semantic.clear,'Remove only the derived semantic cache.')
    n=cmd(sm,'search',semantic.search,'Search verified sources with semantic or hybrid ranking.')
    n.add_argument('query'); n.add_argument('--mode',choices=['semantic','hybrid'],default='hybrid'); search_options(n); embedding_options(n)
    n=cmd(sm,'related',semantic.search,'Find similar records using cached vectors, without provider calls.')
    n.add_argument('id'); search_options(n)
    n=cmd(sm,'evaluate',semantic.evaluate,'Compare keyword and hybrid retrieval against a small labeled JSON dataset.')
    n.add_argument('dataset'); search_options(n); embedding_options(n)
    lib=group('library')
    n=cmd(lib,'discover',library.discover,'Inspect reusable candidates in registered project assets.'); n.add_argument('--project',required=True)
    n=cmd(lib,'propose',library.propose,'Propose a version from a registered asset.'); n.add_argument('asset_id'); n.add_argument('--name',required=True); n.add_argument('--description',required=True); n.add_argument('--license',required=True); n.add_argument('--requirements',required=True); n.add_argument('--depends-on',action='append',default=[])
    for action in ('approve','reject'):
        n=cmd(lib,action,library.review,'Record an explicit hash-bound review.'); n.add_argument('id'); n.add_argument('--sha256',required=True); n.add_argument('--reviewer',required=True); n.add_argument('--notes',required=True)
    cmd(lib,'promote',library.promote,'Copy approved bytes into global library.').add_argument('id')
    n=cmd(lib,'list',library.list_items,'List library versions and review states.'); n.add_argument('--name'); n.add_argument('--status',choices=['proposed','approved','rejected','promoted'])
    cmd(lib,'show',library.show,'Inspect provenance and reuse history.').add_argument('id')
    n=cmd(lib,'search',library.search,'Search reviewed library metadata.'); n.add_argument('query'); n.add_argument('--limit',type=int,default=10)
    n=cmd(lib,'reuse',library.reuse,'Copy a reviewed version into a registered project.'); n.add_argument('id'); n.add_argument('--project',required=True); n.add_argument('--path',required=True)
    cmd(lib,'verify',library.verify,'Check promoted file hashes and report orphan files.')
    wf=group('workflow')
    cmd(wf,'register',workflows.register,'Register an immutable named workflow definition.').add_argument('file')
    cmd(wf,'list',workflows.list_definitions,'List registered workflows.')
    cmd(wf,'show',workflows.show,'Show a registered definition.').add_argument('name')
    for action,func in (('plan',workflows.plan),('run',workflows.run)):
        n=cmd(wf,action,func,'Preview bound steps or start a persistent run.'); n.add_argument('name'); n.add_argument('--inputs',default='{}')
        if action=='run': n.add_argument('--max-steps',type=int,default=32)
    n=cmd(wf,'resume',workflows.resume,'Resume a paused or approved run.'); n.add_argument('id'); n.add_argument('--max-steps',type=int,default=32)
    n=cmd(wf,'status',workflows.status,'Inspect persistent run state.'); n.add_argument('id'); n.add_argument('--full',action='store_true')
    cmd(wf,'runs',workflows.list_runs,'List run histories.')
    n=cmd(wf,'approve',workflows.approve,'Approve exact bound step, without executing it.'); n.add_argument('id'); n.add_argument('step'); n.add_argument('--sha256',required=True); n.add_argument('--reviewer',required=True); n.add_argument('--notes',required=True)
    n=cmd(wf,'cancel',workflows.cancel,'Cancel between invocations; no rollback.'); n.add_argument('id'); n.add_argument('--notes',required=True)
    n=cmd(wf,'resolve',workflows.resolve,'Record manual reconciliation of a blocked step.'); n.add_argument('id'); n.add_argument('step'); n.add_argument('--decision',choices=['retry','complete'],required=True); n.add_argument('--notes',required=True)
    ag=group('agent')
    n=cmd(ag,'register',agents.register,'Register a scoped cooperative worker.'); n.add_argument('name'); n.add_argument('--role',required=True); n.add_argument('--adapter',choices=['external','builtin'],default='external'); n.add_argument('--project',action='append',required=True); n.add_argument('--capability',choices=agents.CAPABILITIES,action='append',required=True)
    cmd(ag,'list',agents.agent_list,'List agents.')
    cmd(ag,'show',agents.agent_show,'Inspect agent permissions.').add_argument('name')
    cmd(ag,'disable',agents.disable,'Disable an agent; revoke cooperative access.').add_argument('name')
    cmd(ag,'metrics',agents.metrics,'Summarize observed queue events.')
    tk=group('task')
    n=cmd(tk,'delegate',agents.delegate,'Create a scoped task.'); n.add_argument('--project',required=True); n.add_argument('--capability',choices=agents.CAPABILITIES,required=True); n.add_argument('--objective',required=True); n.add_argument('--acceptance',required=True); n.add_argument('--agent'); n.add_argument('--depends-on',action='append',default=[])
    n=cmd(tk,'list',agents.task_list,'List task summaries.'); n.add_argument('--project'); n.add_argument('--agent'); n.add_argument('--status',choices=sorted(agents.STATES))
    cmd(tk,'show',agents.task_show,'Inspect task, report and history.').add_argument('id')
    n=cmd(tk,'claim',agents.claim,'Claim a ready eligible task.'); n.add_argument('--agent',required=True); n.add_argument('--id'); n.add_argument('--seconds',type=int,default=900)
    for action,fn in [('renew',agents.renew),('handoff',agents.handoff),('submit',agents.submit),('execute',agents.execute),('fail',agents.fail_task)]:
        n=cmd(tk,action,fn,'Operate on a leased task.'); n.add_argument('id'); n.add_argument('--agent',required=True); n.add_argument('--token',required=True)
        if action=='renew': n.add_argument('--seconds',type=int,default=900)
        if action=='submit': n.add_argument('--file',required=True)
        if action=='fail': n.add_argument('--notes',required=True)
    n=cmd(tk,'review',agents.review,'Review exact submitted report.'); n.add_argument('id'); n.add_argument('--sha256',required=True); n.add_argument('--decision',choices=['accept','reject'],required=True); n.add_argument('--reviewer',required=True); n.add_argument('--notes',required=True)
    for action,fn in [('recover',agents.recover),('retry',agents.retry),('cancel',agents.cancel)]:
        n=cmd(tk,action,fn,'Operator task reconciliation.'); n.add_argument('id'); n.add_argument('--notes',required=True)
    fa=group('factory')
    n=cmd(fa,'idea-add',factory.add_idea,'Capture a project opportunity.'); n.add_argument('name'); n.add_argument('--objective',required=True); n.add_argument('--audience',required=True)
    cmd(fa,'ideas',factory.ideas,'List ideas and evaluations.')
    n=cmd(fa,'evaluate',factory.evaluate,'Record seven operator estimates (1–5).'); n.add_argument('name'); n.add_argument('--notes',required=True)
    for dimension in factory.DIMENSIONS: n.add_argument('--'+dimension,type=int,required=True)
    n=cmd(fa,'create',factory.create,'Attach evaluated idea to existing project.'); n.add_argument('name'); n.add_argument('--idea',required=True); n.add_argument('--project',required=True)
    cmd(fa,'list',factory.list_productions,'List production pipelines.')
    cmd(fa,'show',factory.show,'Inspect production stages and tasks.').add_argument('name')
    n=cmd(fa,'delegate',factory.delegate,'Delegate current stage, idempotently.'); n.add_argument('name'); n.add_argument('--agent'); n.add_argument('--stage',choices=list(factory.STAGES))
    n=cmd(fa,'rework',factory.rework,'Replace reconciled current task; preserve history.'); n.add_argument('name'); n.add_argument('--notes',required=True)
    for action,fn in [('inspect',factory.inspect),('review',factory.review)]:
        n=cmd(fa,action,fn,'Inspect or review exact stage evidence.'); n.add_argument('name'); n.add_argument('--evidence',action='append',required=True)
        if action=='review':
            n.add_argument('--sha256',required=True); n.add_argument('--decision',choices=['accept','hold'],required=True); n.add_argument('--tests-outcome',choices=['passed','failed','not-run']); n.add_argument('--reviewer',required=True); n.add_argument('--notes',required=True)
    cmd(fa,'report',factory.report,'Generate a draft evidence/portfolio record.').add_argument('name')
    n=cmd(sub,'dashboard',None,'Start the local browser dashboard.'); n.add_argument('--port',type=int,default=8765); n.add_argument('--no-browser',action='store_true')
    return p

def main(argv=None):
    args=parser().parse_args(argv)
    try:
        if args.command=='dashboard':
            from .dashboard import serve
            return serve(Path(args.workspace).expanduser().resolve(),args.port,not args.no_browser)
        result,task_mode=execute(args)
        print(retrieval.encoded(result) if task_mode else json.dumps(result,ensure_ascii=True,indent=None if args.json else 2))
        return 1 if (args.command=='doctor' or (args.command=='library' and args.action=='verify')) and not result['ok'] else 0
    except (Error,OSError,ValueError,TypeError,KeyError,sqlite3.Error) as e:
        print(f'PAIOS error: {e}',file=sys.stderr)
        return 1


def execute(args):
    """Shared service dispatch for the CLI and the local dashboard."""
    w=Path(args.workspace).expanduser().resolve()
    if not math.isfinite(args.lock_timeout) or args.lock_timeout < 0:
        raise Error('Lock timeout must be a finite nonnegative number.')
    mutating = (args.command == 'init' or
                (args.command, getattr(args,'action',None)) in {
                    ('project','new'), ('project','adopt'), ('session','start'),
                    ('session','end'), ('asset','register'), ('knowledge','index'), ('knowledge','rebuild'), ('semantic','build'), ('semantic','clear'), ('library','propose'), ('library','approve'), ('library','reject'), ('library','promote'), ('library','reuse'), ('workflow','register'), ('workflow','run'), ('workflow','resume'), ('workflow','approve'), ('workflow','cancel'), ('workflow','resolve'), ('agent','register'), ('agent','disable'), ('task','delegate'), ('task','claim'), ('task','renew'), ('task','submit'), ('task','execute'), ('task','fail'), ('task','review'), ('task','recover'), ('task','retry'), ('task','cancel'), ('factory','idea-add'), ('factory','evaluate'), ('factory','create'), ('factory','delegate'), ('factory','review'), ('factory','rework')})
    if args.command == 'init':
        # Preserve the v2.0 preflight: do not create metadata on a directory conflict.
        for name in (*FOLDERS, '.paios'):
            d = safe(w,name)
            if d.exists() and not d.is_dir():
                raise Error(f'Expected directory: {d}')
        if safe(w,'.paios/config.json').exists():
            config(w)
        w.mkdir(parents=True, exist_ok=True)
        safe(w,'.paios').mkdir(exist_ok=True)
    elif mutating:
        config(w)
    with workspace_lock(w, args.lock_timeout) if mutating else nullcontext():
        task_mode = args.command=='context' and args.task is not None
        if args.command=='context' and args.retrieval=='keyword' and (args.provider or args.model or args.revision or args.endpoint or args.allow_network):
            raise Error('Embedding options require --retrieval semantic or hybrid and --task.')
        if task_mode:
            args.budget = 12000 if args.budget is None else args.budget
            args.limit = 8 if args.limit is None else args.limit
            result=retrieval.build(w,args)
        else:
            if args.command=='context' and (args.budget is not None or args.limit is not None or args.include_global or args.include_project or args.no_session or args.retrieval!='keyword'):
                raise Error('Context options require --task.')
            result=args.func(w,args)
    return result,task_mode
