"""Disposable built-in two-worker demo. Never use synthetic reviews on real tasks."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from paios_core.cli import main

with tempfile.TemporaryDirectory(prefix='paios-v5-demo-') as w:
    def cli(*args):
        output=io.StringIO()
        with contextlib.redirect_stdout(output):
            rc=main(['--workspace',w,'--json',*args])
        if rc: raise SystemExit(rc)
        return json.loads(output.getvalue())
    cli('init'); cli('project','new','demo')
    previous=None
    for name,cap in [('inspector','project.inspect'),('context-worker','context.retrieve')]:
        cli('agent','register',name,'--role',name,'--project','demo','--capability',cap,'--adapter','builtin')
        dep=['--depends-on',previous] if previous else []
        t=cli('task','delegate','--project','demo','--capability',cap,'--objective','Inspect demo project','--acceptance','Return local inspection result','--agent',name,*dep)
        lease=cli('task','claim','--agent',name,'--id',t['id'])
        options=['--agent',name,'--token',lease['lease_token']]
        h=cli('task','handoff',t['id'],*options)
        result=cli('task','execute',t['id'],*options)
        # Synthetic review only, for this disposable test fixture.
        cli('task','review',t['id'],'--decision','accept','--sha256',result['report_sha256'],'--reviewer','demo-fixture','--notes','Synthetic demo acceptance only')
        print(json.dumps({'agent':name,'task':t['id'],'dependency_count':len(h['dependencies']),'status':'accepted (synthetic demo)'},indent=2))
        previous=t['id']
    print(json.dumps(cli('agent','metrics'),indent=2))
