import contextlib
import io
import json
import tempfile
import unittest
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from paios_core.cli import main
from paios_core import agents

ROOT=Path(__file__).resolve().parents[1]
class AgentTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.base=Path(tmp.name); self.w=self.base/'workspace'
        self.cli('init'); self.cli('project','new','alpha'); self.cli('project','new','beta')
    def cli(self,*args,ok=True):
        out,err=io.StringIO(),io.StringIO()
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err): code=main(['--workspace',str(self.w),'--json',*args])
        if ok: self.assertEqual(code,0,err.getvalue()); return json.loads(out.getvalue())
        self.assertNotEqual(code,0); return err.getvalue()
    def reg(self,name='worker',project='alpha',cap='research',adapter='external',ok=True):
        return self.cli('agent','register',name,'--role','Specialist','--project',project,'--capability',cap,'--adapter',adapter,ok=ok)
    def task(self,project='alpha',cap='research',extra=(),ok=True):
        return self.cli('task','delegate','--project',project,'--capability',cap,'--objective','Study data collectors','--acceptance','Provide evidence and limitations',*extra,ok=ok)
    def claim(self,t,name='worker',seconds='900',ok=True):
        return self.cli('task','claim','--agent',name,'--id',t['id'],'--seconds',seconds,ok=ok)
    def leased(self,t,lease,command,*extra,name='worker',ok=True):
        return self.cli('task',command,t['id'],'--agent',name,'--token',lease['lease_token'],*extra,ok=ok)
    def submit(self,t,lease,report=None,ok=True):
        p=self.base/'report.json'; p.write_text(json.dumps(report if report is not None else {'summary':'Test result','evidence':['Observed example']})); return self.leased(t,lease,'submit','--file',str(p),ok=ok)
    def review(self,t,decision='accept',sha=None,ok=True):
        return self.cli('task','review',t['id'],'--sha256',sha or t['report_sha256'],'--decision',decision,'--reviewer','Owner','--notes','Reviewed actual report',ok=ok)
    def test_external_lifecycle(self):
        self.reg(); t=self.task(); l=self.claim(t); self.assertEqual(l['task']['status'],'leased'); self.assertEqual(self.leased(t,l,'handoff')['task']['project'],'alpha'); s=self.submit(t,l); self.assertEqual(s['status'],'submitted'); self.assertEqual(self.review(s)['status'],'accepted'); self.assertEqual(self.cli('agent','metrics')['agents'][0]['accepted'],1)
    def test_scope_and_capability(self):
        self.reg(); self.claim(self.task('beta'),ok=False); self.claim(self.task(cap='testing'),ok=False); self.task('beta',extra=('--agent','worker'),ok=False)
    def test_assigned_agent(self):
        self.reg(); self.reg('other'); t=self.task(extra=('--agent','other')); self.claim(t,ok=False); self.claim(t,'other')
    def test_register_validation(self):
        self.reg(); self.reg(ok=False); self.reg('bad',project='missing',ok=False); self.reg('builtin',adapter='builtin',ok=False)
    def test_lease_token_hidden_and_invalid(self):
        self.reg(); t=self.task(); l=self.claim(t); self.assertNotIn(l['lease_token'],(self.w/'.paios/agents.json').read_text()); self.assertNotIn('token_hash',json.dumps(self.cli('task','show',t['id']))); self.leased(t,{'lease_token':'0'*64},'handoff',ok=False); self.claim(t,ok=False)
    def test_renew_and_expiry(self):
        self.reg(); t=self.task()
        with patch.object(agents.time,'time',return_value=100): l=self.claim(t,seconds='10')
        with patch.object(agents.time,'time',return_value=105): self.assertEqual(self.leased(t,l,'renew','--seconds','30')['lease']['expires_at'],135)
        with patch.object(agents.time,'time',return_value=136):
            self.leased(t,l,'handoff',ok=False); self.claim(t,ok=False); self.cli('task','recover',t['id'],'--notes','Inspected old worker effects')
        self.cli('task','retry',t['id'],'--notes','Worker stopped'); new=self.claim(t); self.assertNotEqual(l['lease_token'],new['lease_token']); self.leased(t,l,'handoff',ok=False)
    def test_recover_active_refused(self):
        self.reg(); t=self.task(); self.claim(t); self.cli('task','recover',t['id'],'--notes','too soon',ok=False)
    def test_disable_revokes(self):
        self.reg(); t=self.task(); l=self.claim(t); self.cli('agent','disable','worker'); self.leased(t,l,'handoff',ok=False); self.claim(self.task(),ok=False)
    def test_dependency_review_gate(self):
        self.reg(); first=self.task(); second=self.task(extra=('--depends-on',first['id'])); self.claim(second,ok=False); r=self.submit(first,self.claim(first)); self.claim(second,ok=False); self.review(r); h=self.leased(second,self.claim(second),'handoff'); self.assertEqual(h['dependencies'][0]['summary'],'Test result')
    def test_cross_project_dependency(self):
        t=self.task(); self.task('beta',extra=('--depends-on',t['id']),ok=False)
    def test_hash_bound_review(self):
        self.reg(); t=self.task(); s=self.submit(t,self.claim(t)); self.review(s,sha='0'*64,ok=False); p=self.w/'.paios/agents.json'; c=json.loads(p.read_text()); c['tasks'][t['id']]['report']['summary']='changed'; p.write_text(json.dumps(c)); self.review(s,ok=False)
    def test_reject_retry_and_cap(self):
        self.reg(); t=self.task()
        for i in range(5):
            l=self.claim(t); s=self.submit(t,l); self.review(s,'reject'); self.cli('task','retry',t['id'],'--notes','Rework',ok=i<4)
        self.claim(t,ok=False); self.assertEqual(self.cli('agent','metrics')['agents'][0]['rejected'],5)
    def test_failure_cancel(self):
        self.reg(); t=self.task(); l=self.claim(t); self.leased(t,l,'fail','--notes','Worker reported error'); self.cli('task','retry',t['id'],'--notes','Verified safe retry'); new=self.claim(t); self.cli('task','cancel',t['id'],'--notes','Stop'); self.submit(t,new,ok=False)
    def test_invalid_reports(self):
        self.reg(); t=self.task(); l=self.claim(t)
        for r in ({'summary':'No evidence field'},{'summary':'x','evidence':'not list'},{'summary':'password: example1234','evidence':[]},{'summary':'x','evidence':[],'output':'a'*33000}): self.submit(t,l,r,ok=False)
        self.assertEqual(self.cli('task','show',t['id'])['status'],'leased')
    def test_builtin(self):
        self.reg(cap='project.inspect',adapter='builtin'); t=self.task(cap='project.inspect'); l=self.claim(t); self.submit(t,l,ok=False); s=self.leased(t,l,'execute'); self.assertEqual(s['report']['output']['project']['name'],'alpha'); self.review(s)
    def test_builtin_context_project_only(self):
        self.reg(cap='context.retrieve',adapter='builtin'); t=self.task(cap='context.retrieve'); l=self.claim(t); s=self.leased(t,l,'execute'); out=s['report']['output']; self.assertNotIn('beta',json.dumps(out)); self.assertEqual(s['status'],'submitted')
    def test_workflow_delegation_gate(self):
        self.reg(); p=self.base/'flow.json'; p.write_text(json.dumps({'schema':1,'name':'assign-research','steps':[{'id':'delegate','action':'task.delegate','approval':True,'args':{'project':'alpha','capability':'research','objective':'Research','acceptance':'Evidence'}}]})); self.cli('workflow','register',str(p)); r=self.cli('workflow','run','assign-research'); self.assertEqual(self.cli('task','list')['tasks'],[]); self.cli('workflow','approve',r['id'],'delegate','--sha256',r['steps']['delegate']['approval_sha256'],'--reviewer','Owner','--notes','Reviewed'); self.assertEqual(self.cli('workflow','resume',r['id'])['status'],'succeeded'); self.assertEqual(len(self.cli('task','list')['tasks']),1); self.cli('workflow','resume',r['id']); self.assertEqual(len(self.cli('task','list')['tasks']),1)
    def test_concurrent_claim(self):
        self.reg(); self.reg('other'); t=self.task()
        def claim(name): return subprocess.run([sys.executable,str(ROOT/'paios.py'),'--workspace',str(self.w),'task','claim','--agent',name,'--id',t['id']],capture_output=True,text=True,timeout=20)
        with ThreadPoolExecutor(max_workers=2) as pool: rs=list(pool.map(claim,['worker','other']))
        self.assertEqual(sum(r.returncode==0 for r in rs),1)
    def test_symlink_catalog(self):
        p=self.w/'.paios/agents.json'; other=self.base/'outside.json'; other.write_text('{}'); p.symlink_to(other); self.cli('agent','list',ok=False); self.assertEqual(other.read_text(),'{}')
    def test_no_index_context_does_not_create_index(self):
        self.reg(); t=self.task(); self.leased(t,self.claim(t),'handoff'); self.assertFalse((self.w/'.paios/knowledge.sqlite3').exists())
