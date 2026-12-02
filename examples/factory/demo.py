"""Disposable demonstration: real tiny Python test, synthetic business/evidence reviews."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from paios_core.cli import main
from paios_core.factory import STAGES, DIMENSIONS

def demo():
    with tempfile.TemporaryDirectory(prefix='paios-v7-demo-') as tmp:
        w=Path(tmp)/'workspace'
        def cli(*args):
            out=io.StringIO()
            with contextlib.redirect_stdout(out): rc=main(['--workspace',str(w),'--json',*args])
            if rc: raise SystemExit(rc)
            return json.loads(out.getvalue())
        cli('init'); cli('project','new','demo','--template','commercial')
        cli('factory','idea-add','fixture','--objective','Demonstrate the factory with a tiny addition function','--audience','Synthetic demonstration only')
        cli('factory','evaluate','fixture',*sum((['--'+k,'3'] for k in DIMENSIONS),[]),'--notes','Synthetic estimates; not real market research')
        cli('factory','create','demo','--idea','fixture','--project','demo')
        for cap in sorted({v[0] for v in STAGES.values()}):
            cli('agent','register',cap,'--role','Synthetic demo worker','--project','demo','--capability',cap)
        project=w/'projects/demo'
        for stage,(cap,_) in STAGES.items():
            t=cli('factory','delegate','demo','--stage',stage,'--agent',cap)['task']; lease=cli('task','claim','--agent',cap,'--id',t['id'])
            opts=['--agent',cap,'--token',lease['lease_token']]
            cli('task','handoff',t['id'],*opts)
            evidence=f'docs/{stage}.md'; text=f'# {stage}\nSynthetic demonstration of the {stage} stage; not real business validation.\n'
            if stage=='build':
                (project/'src/addition.py').write_text('def add(a,b):\n    return a+b\n',encoding='utf-8'); text+='Created src/addition.py.\n'
            if stage=='verify':
                cmd=[sys.executable,'-c','from addition import add; assert add(2,3)==5; assert add(-1,1)==0; print("2 assertions passed")']
                p=subprocess.run(cmd,cwd=project/'src',capture_output=True,text=True,timeout=10,check=True)
                text+=f'Actual command: {cmd!r}\nExit code: {p.returncode}\nOutput: {p.stdout}\n'
            (project/evidence).write_text(text,encoding='utf-8')
            f=Path(tmp)/'report.json'; f.write_text(json.dumps({'summary':f'Demo {stage} result','evidence':[evidence]}),encoding='utf-8')
            r=cli('task','submit',t['id'],*opts,'--file',str(f))
            cli('task','review',t['id'],'--sha256',r['report_sha256'],'--decision','accept','--reviewer','Synthetic fixture','--notes','Demo only; not real review')
            paths=['--evidence',evidence]+(['--evidence','src/addition.py'] if stage=='build' else [])
            h=cli('factory','inspect','demo',*paths)['sha256']
            cli('factory','review','demo',*paths,'--sha256',h,'--decision','accept','--reviewer','Synthetic fixture','--notes','Disposable demo only',*(['--tests-outcome','passed'] if stage=='verify' else []))
        print(cli('factory','report','demo')['markdown'])
if __name__=='__main__': demo()
