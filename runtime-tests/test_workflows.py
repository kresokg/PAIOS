import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from paios_core.cli import main
from paios_core import workflows as wf
from paios_core.common import Error

class WorkflowTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name); self.w=self.base/'workspace'
        self.cli('init')
    def cli(self,*args,ok=True):
        out,err=io.StringIO(),io.StringIO()
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
            code=main(['--workspace',str(self.w),'--json',*args])
        if ok:
            self.assertEqual(code,0,err.getvalue()); return json.loads(out.getvalue())
        self.assertNotEqual(code,0); return err.getvalue()
    def step(self,id,action,args=None,**extra): return {'id':id,'action':action,'args':args or {},**extra}
    def register(self,steps,inputs=None,name='demo-flow',ok=True):
        p=self.base/'definition.json'; p.write_text(json.dumps({'schema':1,'name':name,'inputs':inputs or [],'steps':steps}))
        return self.cli('workflow','register',str(p),ok=ok)
    def run_flow(self,**inputs): return self.cli('workflow','run','demo-flow','--inputs',json.dumps(inputs))
    def approve(self,r,step='create'):
        return self.cli('workflow','approve',r['id'],step,'--sha256',r['steps'][step]['approval_sha256'],'--reviewer','Owner','--notes','Reviewed bound operation')
    def resume(self,r): return self.cli('workflow','resume',r['id'])
    def write_flow(self):
        self.register([self.step('create','project.new',{'name':{'input':'project'}},approval=True), self.step('show','project.show',{'name':{'input':'project'}},needs=['create'])],['project'])
    def test_plan_no_side_effects(self):
        self.write_flow(); before=set(self.w.rglob('*'))
        p=self.cli('workflow','plan','demo-flow','--inputs','{"project":"alpha"}')
        self.assertTrue(p['dry_run']); self.assertEqual(p['steps'][0]['args']['name'],'alpha')
        self.assertEqual(set(self.w.rglob('*')),before)
    def test_gate_resume(self):
        self.write_flow(); r=self.run_flow(project='alpha'); self.assertEqual(r['status'],'waiting_approval')
        self.assertFalse((self.w/'projects/alpha').exists()); self.assertEqual(self.resume(r),r)
        self.approve(r); self.assertFalse((self.w/'projects/alpha').exists())
        done=self.resume(r); self.assertEqual(done['status'],'succeeded')
        self.assertEqual(self.resume(done),done); self.assertTrue((self.w/'projects/alpha/README.md').exists())
    def test_wrong_approval(self):
        self.write_flow(); r=self.run_flow(project='alpha')
        self.cli('workflow','approve',r['id'],'create','--sha256','0'*64,'--reviewer','Owner','--notes','x',ok=False)
        self.assertEqual(self.resume(r)['status'],'waiting_approval')
    def test_invalid_definitions(self):
        for steps in [[self.step('x','shell.run')],[self.step('x','project.new',{'name':'alpha'})],[self.step('x','knowledge.status',needs=['later'])],[self.step('x','knowledge.status',retries=9)],[self.step('x','project.new',{'name':'../alpha'},approval=True)],[self.step('x','knowledge.status',{'unknown':True})],[self.step('x','knowledge.status',approval=True,retries=1)]]:
            self.register(steps,ok=False)
        self.assertEqual(self.cli('workflow','list')['workflows'],[])
    def test_inputs(self):
        self.write_flow()
        for value in ('{}','{"project":true}','{"project":"../escape"}','{"project":"alpha","other":1}'):
            self.cli('workflow','run','demo-flow','--inputs',value,ok=False)
        self.assertEqual(self.cli('workflow','runs')['runs'],[])
    def test_immutable_registration(self):
        steps=[self.step('status','knowledge.status')]; self.register(steps); self.register(steps,ok=False)
        self.assertEqual(self.cli('workflow','show','demo-flow')['definition']['steps'],steps)
    def test_conditions_and_skip(self):
        self.register([self.step('index','knowledge.status'),self.step('skip','library.search',{'query':'abc'},needs=['index'],when={'step':'index','field':'exists','equals':True}),self.step('dependent','knowledge.status',needs=['skip']),self.step('last','knowledge.status')])
        r=self.run_flow(); self.assertEqual([x['status'] for x in r['steps'].values()],['succeeded','skipped','skipped','succeeded'])
    def test_condition_true(self):
        self.register([self.step('index','knowledge.status'),self.step('next','knowledge.status',needs=['index'],when={'step':'index','field':'exists','equals':False})]); self.assertEqual(self.run_flow()['steps']['next']['status'],'succeeded')
    def test_missing_condition_field_blocks(self):
        self.register([self.step('a','knowledge.status'),self.step('b','knowledge.status',needs=['a'],when={'step':'a','field':'missing','equals':False})]); self.assertEqual(self.run_flow()['status'],'blocked')
    def test_read_retry(self):
        self.register([self.step('status','knowledge.status',retries=2)])
        with patch.object(wf,'invoke',side_effect=[Error('temporary'),Error('temporary'),{'exists':False}]) as mock:
            r=self.run_flow(); self.assertEqual(mock.call_count,3)
        self.assertEqual(r['steps']['status']['attempts'],3); self.assertEqual(r['status'],'succeeded')
    def test_failed_read_resolution(self):
        self.register([self.step('status','knowledge.status')])
        with patch.object(wf,'invoke',side_effect=Error('temporary')): r=self.run_flow()
        self.assertEqual(self.resume(r)['status'],'blocked')
        self.cli('workflow','resolve',r['id'],'status','--decision','retry','--notes','Fixed temporary issue')
        self.assertEqual(self.resume(r)['status'],'succeeded')
    def test_interrupted_write_no_replay(self):
        self.write_flow(); r=self.run_flow(project='alpha'); self.approve(r)
        with patch.object(wf,'invoke',side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt): self.resume(r)
        self.assertEqual(self.resume(r)['steps']['create']['status'],'uncertain')
        self.assertFalse((self.w/'projects/alpha').exists())
        self.cli('workflow','resolve',r['id'],'create','--decision','retry','--notes','Inspected; project absent')
        new=self.resume(r); self.assertNotEqual(r['steps']['create']['approval_sha256'],new['steps']['create']['approval_sha256'])
        self.approve(new); self.assertEqual(self.resume(new)['status'],'succeeded')
    def test_mutation_failure_is_uncertain(self):
        self.write_flow(); r=self.run_flow(project='alpha'); self.approve(r)
        self.cli('project','new','alpha')
        result=self.resume(r); self.assertEqual(result['steps']['create']['status'],'uncertain')
        self.cli('workflow','resolve',r['id'],'create','--decision','complete','--notes','Operator verified preexisting project')
        self.assertEqual(self.resume(r)['steps']['create']['status'],'operator_completed')
    def test_cancel(self):
        self.write_flow(); r=self.run_flow(project='alpha'); self.cli('workflow','cancel',r['id'],'--notes','Stop')
        self.assertEqual(self.resume(r)['status'],'cancelled'); self.assertFalse((self.w/'projects/alpha').exists())
    def test_step_budget(self):
        self.register([self.step('a','knowledge.status'),self.step('b','knowledge.status',needs=['a'])]); r=self.cli('workflow','run','demo-flow','--max-steps','1'); self.assertEqual(r['status'],'paused'); self.assertEqual(self.resume(r)['status'],'succeeded')
    def test_index_context_integration(self):
        self.cli('project','new','alpha'); (self.w/'projects/alpha/docs/note.md').write_text('# Collector\nReliable collector pipeline')
        self.register([self.step('index','knowledge.index',{'project':['alpha']},approval=True),self.step('context','context.keyword',{'name':'alpha','task':'collector pipeline'},needs=['index']),self.step('library','library.discover',{'project':'alpha'},needs=['context'])]); r=self.run_flow(); self.approve(r,'index'); r=self.resume(r); self.assertEqual(r['status'],'succeeded'); full=self.cli('workflow','status',r['id'],'--full'); self.assertTrue(full['steps']['context']['output']['evidence'])
    def test_snapshot_and_path_validation(self):
        self.write_flow(); r=self.run_flow(project='alpha'); self.cli('workflow','status','../x',ok=False)
        path=wf.runpath(self.w,r['id']); d=json.loads(path.read_text()); d['args']['create']['name']='other'; path.write_text(json.dumps(d)); self.cli('workflow','resume',r['id'],ok=False)
    def test_output_budget(self):
        self.register([self.step('a','knowledge.status')])
        with patch.object(wf,'invoke',return_value={'text':'x'*70000}): r=self.run_flow()
        self.assertTrue(self.cli('workflow','status',r['id'],'--full')['steps']['a']['output']['omitted'])

if __name__=='__main__': unittest.main()
