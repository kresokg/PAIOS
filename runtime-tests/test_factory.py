import contextlib, io, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from paios_core.cli import main
from paios_core import factory, agents, dashboard

class FactoryTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.base=Path(tmp.name); self.w=self.base/'workspace'
        self.cli('init'); self.cli('project','new','demo'); self.root=self.w/'projects/demo'
        self.cli('factory','idea-add','idea','--objective','Build a sample application','--audience','Fixture users')
    def cli(self,*args,ok=True):
        out,err=io.StringIO(),io.StringIO()
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err): code=main(['--workspace',str(self.w),'--json',*args])
        if ok: self.assertEqual(code,0,err.getvalue()); return json.loads(out.getvalue())
        self.assertNotEqual(code,0); return err.getvalue()
    def evaluate(self,n='3',ok=True): return self.cli('factory','evaluate','idea',*sum((['--'+k,n] for k in factory.DIMENSIONS),[]),'--notes','Fixture estimates',ok=ok)
    def create(self): self.evaluate(); self.cli('factory','create','prod','--idea','idea','--project','demo')
    def reg(self): self.cli('agent','register','worker','--role','Fixture','--project','demo',*sum((['--capability',k] for k in sorted({v[0] for v in factory.STAGES.values()})),[]))
    def delegate(self): return self.cli('factory','delegate','prod','--agent','worker')['task']
    def accept_task(self,t):
        l=self.cli('task','claim','--agent','worker','--id',t['id']); f=self.base/'report.json'; f.write_text(json.dumps({'summary':'Synthetic fixture result','evidence':['Fixture evidence, not actual product tests']}))
        r=self.cli('task','submit',t['id'],'--agent','worker','--token',l['lease_token'],'--file',str(f))
        return self.cli('task','review',t['id'],'--sha256',r['report_sha256'],'--decision','accept','--reviewer','Fixture','--notes','Synthetic test review')
    def file(self,name='docs/evidence.md',text='Fixture evidence'):
        f=self.root/name; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(text); return name
    def inspect(self,f,ok=True): return self.cli('factory','inspect','prod','--evidence',f,ok=ok)
    def review(self,f,h,decision='accept',ok=True,extra=()): return self.cli('factory','review','prod','--evidence',f,'--sha256',h,'--decision',decision,'--reviewer','Fixture','--notes','Synthetic review',*extra,ok=ok)
    def setup_stage(self): self.create(); self.reg(); self.accept_task(self.delegate()); return self.file()
    def test_evaluation_required(self):
        self.cli('factory','create','prod','--idea','idea','--project','demo',ok=False); self.evaluate('6',ok=False); self.assertEqual(self.evaluate()['weighted_score'],3); self.assertEqual(len(self.cli('factory','ideas')['ideas'][0]['evaluations']),1)
    def test_duplicate_production(self): self.create(); self.cli('factory','create','other','--idea','idea','--project','demo',ok=False)
    def test_no_catalog_read_side_effect(self):
        f=self.w/'.paios/factory.json'; before=f.read_bytes(); self.cli('factory','list'); self.cli('factory','ideas'); self.assertEqual(f.read_bytes(),before)
    def test_idempotent_delegate(self):
        self.create(); self.reg(); a=self.delegate(); b=self.delegate(); self.assertEqual(a['id'],b['id']); self.assertEqual(len(self.cli('task','list')['tasks']),1)
    def test_reservation_recovery(self):
        self.create(); self.reg()
        with patch.object(agents,'delegate',side_effect=OSError('synthetic interruption')): self.cli('factory','delegate','prod','--agent','worker',ok=False)
        state=self.cli('factory','show','prod')['stages'][0]; self.assertEqual(state['task_status'],'reserved'); self.assertEqual(self.delegate()['id'],state['task_id'])
    def test_no_accepted_task_no_review(self): self.create(); self.reg(); self.delegate(); self.inspect(self.file(),ok=False)
    def test_hash_and_hold(self):
        f=self.setup_stage(); h=self.inspect(f)['sha256']; self.review(f,h,'hold'); self.assertEqual(self.cli('factory','show','prod')['current_stage'],'discover'); self.file(text='changed'); self.review(f,h,ok=False); self.review(f,self.inspect(f)['sha256']); self.assertEqual(self.cli('factory','show','prod')['current_stage'],'learn')
    def test_evidence_privacy(self):
        self.setup_stage(); self.inspect('../outside.md',ok=False); self.inspect(self.file('private/e.md'),ok=False); self.inspect(self.file('docs/secret.md'),ok=False); self.inspect(self.file('docs/unsafe.md','password: example1234'),ok=False)
        (self.root/'docs/link.md').symlink_to(self.root/'docs/evidence.md'); self.inspect('docs/link.md',ok=False)
        (self.w/'.paios/knowledge-ignore.txt').write_text('projects/demo/docs/evidence.md'); self.inspect('docs/evidence.md',ok=False)
    def test_tampered_report(self):
        f=self.setup_stage(); p=self.w/'.paios/agents.json'; c=json.loads(p.read_text()); t=next(iter(c['tasks'].values())); t['report']['summary']='changed'; p.write_text(json.dumps(c)); self.inspect(f,ok=False)
    def test_stale_report(self):
        f=self.setup_stage(); self.review(f,self.inspect(f)['sha256']); self.assertTrue(self.cli('factory','report','prod')['current_evidence_matches']); self.file(text='changed later'); r=self.cli('factory','report','prod'); self.assertFalse(r['current_evidence_matches']); self.assertIn('not proof',r['markdown'])
    def test_complete_nine_stages(self):
        self.create(); self.reg(); prev=[]
        for k in factory.STAGES:
            t=self.delegate(); self.assertEqual(t['depends_on'],prev); self.accept_task(t); f=self.file('docs/'+k+'.md'); self.review(f,self.inspect(f)['sha256'],extra=('--tests-outcome','passed') if k=='verify' else ()); prev.append(t['id'])
        r=self.cli('factory','report','prod'); self.assertTrue(r['complete']); self.assertTrue(r['current_evidence_matches']); self.assertEqual(r['reviewed_stages'],9); self.cli('factory','delegate','prod',ok=False)
    def test_verify_requires_pass_attestation(self):
        self.create(); self.reg()
        for k in list(factory.STAGES)[:5]:
            self.accept_task(self.delegate()); f=self.file('docs/'+k+'.md'); h=self.inspect(f)['sha256']
            if k=='verify':
                self.review(f,h,ok=False); self.review(f,h,extra=('--tests-outcome','failed'),ok=False)
                self.review(f,h,'hold',extra=('--tests-outcome','not-run'))
                self.review(f,h,extra=('--tests-outcome','passed'))
            else: self.review(f,h)
        self.assertEqual(self.cli('factory','show','prod')['current_stage'],'document')
    def test_rework_preserves_history(self):
        f=self.setup_stage(); first=self.cli('factory','show','prod')['stages'][0]['task_id']; self.review(f,self.inspect(f)['sha256'],'hold')
        self.cli('factory','rework','prod','--notes','Fixture correction'); second=self.delegate(); self.assertNotEqual(first,second['id']); self.assertEqual(self.cli('task','show',first)['status'],'accepted')
        self.cli('factory','rework','prod','--notes','Cannot replace queued task',ok=False)
    def test_workflow_bridge_and_stale_stage(self):
        self.create(); path=self.base/'flow.json'; path.write_text(json.dumps({'schema':1,'name':'factory-stage','steps':[{'id':'delegate','action':'factory.delegate','args':{'name':'prod','stage':'discover'},'approval':True}]}))
        self.cli('workflow','register',str(path)); r=self.cli('workflow','run','factory-stage'); self.assertEqual(self.cli('task','list')['tasks'],[])
        self.cli('workflow','approve',r['id'],'delegate','--sha256',r['steps']['delegate']['approval_sha256'],'--reviewer','Fixture','--notes','Test only'); self.assertEqual(self.cli('workflow','resume',r['id'])['status'],'succeeded')
        self.assertEqual(len(self.cli('task','list')['tasks']),1); self.cli('factory','delegate','prod','--stage','learn',ok=False)
    def test_dashboard_confirmation_and_parity(self):
        self.create(); self.assertEqual(dashboard.call(self.w,'factory.list',{}),self.cli('factory','list'))
        with self.assertRaises(Exception): dashboard.call(self.w,'factory.delegate',{'name':'prod'},False)
        self.assertEqual(len(dashboard.OPERATIONS),61)

if __name__=='__main__': unittest.main()
