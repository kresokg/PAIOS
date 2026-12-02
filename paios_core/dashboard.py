"""Local-only browser UI. All actions use the same validated CLI dispatch.

This is a single-user control surface, not a remote API or a sandbox.
"""
import hmac
import json
import secrets
import sqlite3
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from .common import Error, VERSION, LAYOUTS
from .agents import CAPABILITIES, STATES

MAX_BODY = 128 * 1024
STATIC = Path(__file__).with_name('dashboard_static')
OPERATIONS = {}


def field(name, label, flag=None, *, required=True, choices=None, kind='text', default=None, hint=''):
    return dict(name=name, label=label, flag=flag, required=required, choices=list(choices or []), kind=kind, default=default, hint=hint)


def op(key, view, title, command, fields=(), *, write=False, primary=False, description=''):
    OPERATIONS[key] = dict(view=view, title=title, command=command.split(), fields=list(fields), write=write, primary=primary, description=description)


P = lambda: field('project','Project slug')
I = lambda: field('id','Record identifier')
N = lambda: field('notes','Review / recovery notes','--notes',kind='area')
R = lambda: field('reviewer','Reviewer','--reviewer')
H = lambda: field('sha256','Exact SHA-256 fingerprint','--sha256',hint='Copy from the inspected record. Do not approve unseen content.')
Q = lambda: field('query','Search query')
S = lambda: field('scope_project','Project slug','--project',required=False)
L = lambda: field('limit','Maximum results','--limit',kind='number',default=10)

op('project.list','Projects','Registered projects','project list',primary=True)
op('project.show','Projects','Inspect project','project show',[P()])
op('project.new','Projects','Create project','project new',[P(),field('template','Template','--template',choices=LAYOUTS,default='standard'),field('description','Description','--description',required=False,kind='area')],write=True)
op('project.adopt','Projects','Adopt existing project','project adopt',[P(),field('description','Description','--description',required=False)],write=True,description='Register an existing directory directly under workspace/projects. No source files are moved.')
op('session.status','Sessions','Session status / resume','session status',[P()],primary=True)
op('session.start','Sessions','Start session','session start',[P(),field('objective','Objective','--objective',kind='area')],write=True)
op('session.end','Sessions','Save and end session','session end',[P(),field('summary','Actual progress','--summary',kind='area'),field('next','Next action','--next',kind='area'),field('tests','Actual test results','--tests',default='Not reported'),field('blockers','Blockers','--blockers',default='Not reported'),field('changed','Changed paths (one per line)','--changed-file',kind='lines',required=False)],write=True)
op('context','Sessions','Build task context','context',[P(),field('task','Task','--task',kind='area'),field('budget','Maximum JSON bytes','--budget',kind='number',default=12000),field('limit','Maximum evidence records','--limit',kind='number',default=8),field('global','Include indexed global knowledge','--include-global',kind='bool',required=False),field('other','Include other indexed projects (one per line)','--include-project',kind='lines',required=False),field('no_session','Exclude session reports','--no-session',kind='bool',required=False)],description='Keyword retrieval only. Review context before sharing it with an AI provider.')
op('knowledge.status','Knowledge','Index status','knowledge status',primary=True)
op('knowledge.search','Knowledge','Search indexed knowledge','knowledge search',[Q(),S(),field('kind','Record type','--kind',choices=['document','asset'],required=False),L()])
op('knowledge.show','Knowledge','Inspect indexed record','knowledge show',[I()])
op('knowledge.index','Knowledge','Refresh index','knowledge index',[field('projects','Registered projects (one per line)','--project',kind='lines',required=False),field('global','Include global directories','--global',kind='bool',required=False),field('all','All registered projects and global directories','--all',kind='bool',required=False)],write=True,description='Explicit scope required. This replaces the previous scope. Indexed text may be sensitive.')
op('semantic.status','Knowledge','Semantic cache status','semantic status')
op('asset.list','Library','Registered asset references','asset list',[field('name','Project slug','--name',required=False)])
op('asset.register','Library','Register asset reference','asset register',[P(),field('path','Project-relative file'),field('kind','Kind','--kind',choices=['code','knowledge','prompt','workflow','template','content','other']),field('description','Description','--description',required=False)],write=True)
op('library.list','Library','Library catalog','library list',[field('status','Review status','--status',choices=['proposed','approved','rejected','promoted'],required=False)],primary=True)
op('library.search','Library','Search promoted assets','library search',[Q(),L()])
op('library.discover','Library','Discover reusable candidates','library discover',[field('project','Project slug','--project')])
op('library.show','Library','Inspect library version','library show',[I()])
op('library.propose','Library','Propose registered asset','library propose',[field('asset_id','Registered asset ID'),field('name','Reusable asset name','--name'),field('description','Description','--description',kind='area'),field('license','Permission / license','--license'),field('requirements','Requirements','--requirements',kind='area'),field('depends','Dependency IDs (one per line)','--depends-on',kind='lines',required=False)],write=True)
for action in ['approve','reject']:
    op('library.'+action,'Approvals',action.title()+' library proposal','library '+action,[I(),H(),R(),N()],write=True)
op('library.promote','Library','Promote approved version','library promote',[I()],write=True)
op('library.reuse','Library','Reuse promoted version','library reuse',[I(),field('project','Target project','--project'),field('path','New project-relative destination','--path')],write=True)
op('library.verify','Library','Verify library integrity','library verify')
op('workflow.list','Workflows','Registered workflows','workflow list',primary=True)
op('workflow.runs','Workflows','Workflow run history','workflow runs')
op('workflow.show','Workflows','Inspect definition','workflow show',[field('name','Workflow name')])
for action in ['plan','run']:
    fs=[field('name','Workflow name'),field('inputs','Inputs (JSON object)','--inputs',kind='area',default='{}')]
    if action=='run': fs.append(field('max_steps','Maximum steps','--max-steps',kind='number',default=32))
    op('workflow.'+action,'Workflows',('Preview workflow' if action=='plan' else 'Start workflow'),'workflow '+action,fs,write=action=='run')
op('workflow.status','Workflows','Inspect run and step approvals','workflow status',[I(),field('full','Full run record','--full',kind='bool',required=False,default=True)])
op('workflow.resume','Workflows','Resume run','workflow resume',[I(),field('max_steps','Maximum steps','--max-steps',kind='number',default=32)],write=True)
op('workflow.approve','Approvals','Approve exact workflow step','workflow approve',[I(),field('step','Step ID'),H(),R(),N()],write=True,description='Records approval only. Resume separately to execute.')
op('workflow.cancel','Workflows','Cancel run','workflow cancel',[I(),N()],write=True)
op('workflow.resolve','Workflows','Reconcile blocked step','workflow resolve',[I(),field('step','Step ID'),field('decision','Verified decision','--decision',choices=['retry','complete']),N()],write=True)
op('agent.list','Agents','Registered agents','agent list',primary=True)
op('agent.show','Agents','Inspect agent','agent show',[field('name','Agent name')])
op('agent.register','Agents','Register agent','agent register',[field('name','Agent name'),field('role','Role','--role'),field('adapter','Adapter','--adapter',choices=['external','builtin'],default='external'),field('projects','Projects (one per line)','--project',kind='lines'),field('capabilities','Capabilities (one or more)','--capability',choices=CAPABILITIES,kind='multi')],write=True)
op('agent.disable','Agents','Disable cooperative agent','agent disable',[field('name','Agent name')],write=True)
op('agent.metrics','Agents','Recorded agent metrics','agent metrics')
op('task.list','Tasks','Task queue','task list',[S(),field('agent','Agent','--agent',required=False),field('status','Task state','--status',choices=sorted(STATES),required=False)],primary=True)
op('task.show','Tasks','Inspect task and report','task show',[I()])
op('task.delegate','Tasks','Delegate task','task delegate',[field('project','Project slug','--project'),field('capability','Capability','--capability',choices=CAPABILITIES),field('objective','Objective','--objective',kind='area'),field('acceptance','Acceptance criteria','--acceptance',kind='area'),field('agent','Assigned agent','--agent',required=False),field('depends','Dependency task IDs (one per line)','--depends-on',kind='lines',required=False)],write=True)
op('task.review','Approvals','Review exact agent report','task review',[I(),H(),field('decision','Decision','--decision',choices=['accept','reject']),R(),N()],write=True)
for action in ['recover','retry','cancel']:
    op('task.'+action,'Tasks',action.title()+' task','task '+action,[I(),N()],write=True)
op('doctor','Settings','Workspace diagnostics','doctor',primary=True)
op('config','Settings','Read configuration','config')
op('init','Settings','Initialize / repair workspace','init',write=True)

# Factory controls use the same local-only dispatcher and confirmation policy.
from .factory import DIMENSIONS, STAGES
FN=lambda: field('name','Production name')
EV=lambda: field('evidence','Evidence paths (one per line)','--evidence',kind='lines')
op('factory.ideas','Factory','Idea registry','factory ideas')
op('factory.idea-add','Factory','Capture idea','factory idea-add',[field('name','Idea slug'),field('objective','Objective','--objective',kind='area'),field('audience','Intended audience','--audience')],write=True)
op('factory.evaluate','Factory','Evaluate idea','factory evaluate',[field('name','Idea slug')]+[field(k,k.title()+' (1–5)','--'+k,kind='number',default=3) for k in DIMENSIONS]+[N()],write=True,description='Scores are operator estimates, not market validation.')
op('factory.create','Factory','Create production pipeline','factory create',[FN(),field('idea','Evaluated idea slug','--idea'),field('project','Existing project slug','--project')],write=True)
op('factory.list','Factory','Production pipelines','factory list',primary=True)
op('factory.show','Factory','Inspect production','factory show',[FN()])
op('factory.delegate','Factory','Delegate next stage','factory delegate',[FN(),field('agent','Assigned agent','--agent',required=False),field('stage','Expected stage','--stage',choices=STAGES,required=False)],write=True)
op('factory.rework','Factory','Rework reconciled current stage','factory rework',[FN(),N()],write=True)
op('factory.inspect','Factory','Inspect stage evidence','factory inspect',[FN(),EV()])
op('factory.review','Factory','Review stage evidence','factory review',[FN(),EV(),H(),field('decision','Decision','--decision',choices=['accept','hold']),field('tests_outcome','Test outcome (verify stage only)','--tests-outcome',choices=['passed','failed','not-run'],required=False),R(),N()],write=True,description='Inspect exact task report and evidence files first; acceptance is not proof of test success.')
op('factory.report','Factory','Draft evidence / portfolio report','factory report',[FN()])


def arguments(workspace, key, values, confirm=False):
    if key not in OPERATIONS or not isinstance(values, dict):
        raise Error('Unknown dashboard operation or invalid fields.')
    spec = OPERATIONS[key]
    if spec['write'] and confirm is not True:
        raise Error('Explicit confirmation is required for this operation.')
    if set(values) - {f['name'] for f in spec['fields']}:
        raise Error('Unexpected input field.')
    argv = ['--workspace',str(workspace),'--json',*spec['command']]
    for f in spec['fields']:
        value = values.get(f['name'], f['default'])
        kind, flag = f['kind'], f['flag']
        if kind == 'bool':
            if value is not None and type(value) is not bool: raise Error('Expected boolean.')
            if value: argv.append(flag)
            continue
        if value is None or value == '' or value == []:
            if f['required']: raise Error('Required: '+f['label'])
            continue
        if kind in ('lines','multi'):
            if not isinstance(value,list) or len(value)>100: raise Error('Expected a bounded list.')
            parts=value
        elif kind=='number':
            if type(value) is not int or abs(value)>1000000: raise Error('Expected bounded integer.')
            parts=[str(value)]
        else: parts=[value]
        for part in parts:
            if not isinstance(part,str) or not part.strip() or len(part)>32000 or '\0' in part: raise Error('Invalid text field: '+f['label'])
            if f['choices'] and part not in f['choices']: raise Error('Invalid selection: '+f['label'])
            if flag: argv.append(flag+'='+part)
            else:
                if part.startswith('-'): raise Error('Positional values cannot start with a hyphen.')
                argv.append(part)
    return argv


def call(workspace, key, values, confirm=False):
    from .cli import parser, execute
    argv=arguments(workspace,key,values,confirm)
    try: args=parser().parse_args(argv)
    except SystemExit: raise Error('Invalid operation arguments.') from None
    result,_=execute(args)
    return result


def overview(workspace):
    results={}
    for key in ('doctor','project.list','knowledge.status','library.list','workflow.runs','agent.list','task.list','semantic.status','factory.list'):
        try: results[key]=call(workspace,key,{})
        except (Error,OSError,ValueError,TypeError,KeyError,sqlite3.Error) as e: results[key]={'error':str(e)}
    return results


class Server(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self, workspace, port=8765):
        if type(port) is not int or not 0<=port<=65535: raise Error('Invalid dashboard port.')
        self.workspace=Path(workspace).resolve()
        self.token=secrets.token_urlsafe(32)
        super().__init__(('127.0.0.1',port),Handler)
        self.host='127.0.0.1:'+str(self.server_port)
        self.origin='http://'+self.host


class Handler(BaseHTTPRequestHandler):
    server_version='PAIOS-dashboard'
    sys_version=''
    def setup(self):
        super().setup(); self.connection.settimeout(15)
    def log_message(self,*args): pass  # do not log task data or tokens
    def reply(self,status,data,ctype='application/json; charset=utf-8'):
        if isinstance(data,dict): data=json.dumps(data,ensure_ascii=True,allow_nan=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type',ctype)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        self.end_headers(); self.wfile.write(data)
    def authorized_host(self):
        return self.headers.get_all('Host')==[self.server.host] and self.headers.get('Sec-Fetch-Site') not in ('cross-site','same-site')
    def do_GET(self):
        if not self.authorized_host(): return self.reply(403,{'error':'Local host required.'})
        routes={'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','application/javascript; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8')}
        if self.path not in routes: return self.reply(404,{'error':'Not found.'})
        name,ctype=routes[self.path]; data=(STATIC/name).read_bytes()
        if name=='index.html': data=data.replace(b'__PAIOS_TOKEN__',self.server.token.encode('ascii'))
        self.reply(200,data,ctype)
    def do_POST(self):
        if (not self.authorized_host() or self.headers.get_all('Origin')!=[self.server.origin]
            or not hmac.compare_digest(self.headers.get('X-PAIOS-Token','').encode('utf-8'),self.server.token.encode('ascii'))):
            return self.reply(403,{'error':'Local origin and dashboard token required.'})
        if self.path!='/api/operation': return self.reply(404,{'error':'Not found.'})
        if self.headers.get_content_type()!='application/json' or self.headers.get('Transfer-Encoding') or len(self.headers.get_all('Content-Length') or [])!=1:
            return self.reply(400,{'error':'Expected bounded JSON request.'})
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<=MAX_BODY: return self.reply(413,{'error':'Request too large or empty.'})
            payload=json.loads(self.rfile.read(size))
            if not isinstance(payload,dict) or set(payload)-{'operation','values','confirm'} or not isinstance(payload.get('operation'),str): raise Error('Invalid request.')
            key=payload['operation']; values=payload.get('values',{})
            if key=='schema': result={'version':VERSION,'workspace':str(self.server.workspace),'operations':OPERATIONS}
            elif key=='overview': result=overview(self.server.workspace)
            else: result=call(self.server.workspace,key,values,payload.get('confirm',False))
            self.reply(200,{'result':result})
        except (Error,OSError,ValueError,TypeError,KeyError,sqlite3.Error) as e:
            self.reply(400,{'error':str(e)})
    def do_OPTIONS(self): self.reply(403,{'error':'Cross-origin access is not allowed.'})


def serve(workspace,port=8765,open_browser=True):
    with Server(workspace,port) as server:
        print('PAIOS '+VERSION+' dashboard: '+server.origin+'/',flush=True)
        print('Workspace: '+str(workspace)+' | Ctrl+C to stop.',flush=True)
        if open_browser:
            try: webbrowser.open(server.origin+'/')
            except webbrowser.Error: pass
        try: server.serve_forever()
        except KeyboardInterrupt: pass
    return 0
