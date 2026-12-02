import http.client
import json
import re
import tempfile
import threading
import unittest
from pathlib import Path
from paios_core import dashboard as d
from paios_core.common import Error
from paios_core.cli import parser, execute

class DashboardTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.w=Path(self.tmp.name)/'workspace'; self.server=d.Server(self.w,0)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start()
        self.addCleanup(self.close_server)
    def close_server(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join(3)
    def req(self,method,path,body=None,headers=None):
        c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=5)
        try:
            h={'Origin':self.server.origin,'X-PAIOS-Token':self.server.token,'Content-Type':'application/json'}
            h.update(headers or {}); c.request(method,path,body=body,headers=h); r=c.getresponse(); return r.status,r.read(),dict(r.getheaders())
        finally:c.close()
    def api(self,key,values=None,confirm=False,code=200,headers=None):
        status,body,_=self.req('POST','/api/operation',json.dumps({'operation':key,'values':values or {},'confirm':confirm}),headers)
        self.assertEqual(status,code,body); return json.loads(body)
    def runop(self,key,values=None,confirm=False): return self.api(key,values,confirm)['result']
    def project(self): self.runop('init',confirm=True); self.runop('project.new',{'project':'demo','template':'agentic'},True)
    def test_static_assets(self):
        status,body,headers=self.req('GET','/'); self.assertEqual(status,200); self.assertIn(self.server.token.encode(),body); self.assertNotIn(b'__PAIOS_TOKEN__',body); self.assertIn('frame-ancestors',headers['Content-Security-Policy']); self.assertEqual(headers['Cache-Control'],'no-store')
        for p in ['/style.css','/app.js']: self.assertEqual(self.req('GET',p)[0],200)
        for p in ['/../paios.py','/.paios/config.json','/api/operation','/index.html?x=1']: self.assertEqual(self.req('GET',p)[0],404)
    def test_host_origin_token(self):
        for h in [{'Host':'evil.example'},{'Origin':'http://evil.example'},{'Origin':'null'},{'X-PAIOS-Token':'wrong'},{'Sec-Fetch-Site':'cross-site'}]: self.api('schema',code=403,headers=h)
        self.assertEqual(self.req('GET','/',headers={'Host':'evil.example'})[0],403)
        self.assertEqual(self.req('OPTIONS','/api/operation')[0],403)
    def test_loopback(self): self.assertEqual(self.server.server_address[0],'127.0.0.1')
    def test_body_validation(self):
        for body in ['{','[]','{"operation": []}']: self.assertEqual(self.req('POST','/api/operation',body)[0],400)
        self.assertEqual(self.req('POST','/api/operation','x'*(d.MAX_BODY+1))[0],413)
        self.assertEqual(self.req('POST','/api/operation','{}',{'Content-Type':'text/plain'})[0],400)
    def test_readonly_overview_before_init(self):
        result=self.runop('overview'); self.assertFalse(result['doctor']['ok']); self.assertFalse(self.w.exists())
    def test_schema(self):
        schema=self.runop('schema'); self.assertEqual(schema['version'],'7.0.0'); self.assertEqual(schema['workspace'],str(self.w)); self.assertEqual(len(schema['operations']),61)
        self.assertFalse(any('token' in f['name'] for op in schema['operations'].values() for f in op['fields']))
    def test_reject_unknown_and_unconfirmed(self):
        self.api('shell',{'cmd':'echo hi'},code=400); self.api('init',code=400); self.assertFalse(self.w.exists())
        self.api('doctor',{'workspace':'/tmp/other'},code=400)
    def test_cli_parity(self):
        self.project(); result=self.runop('project.list'); expected,_=execute(parser().parse_args(['--workspace',str(self.w),'project','list'])); self.assertEqual(result,expected)
        self.api('project.new',{'project':'demo'},True,400); self.api('project.new',{'project':'../escape'},True,400)
    def test_input_injection_and_types(self):
        self.project(); self.api('project.show',{'project':'--help'},code=400); self.api('knowledge.search',{'query':'abc','limit':True},code=400)
        self.api('knowledge.index',{'projects':'demo'},True,400); self.api('knowledge.index',{'global':'false'},True,400)
        argv=d.arguments(self.w,'project.new',{'project':'safe','description':'--workspace=/tmp/other'},True); self.assertIn('--description=--workspace=/tmp/other',argv)
    def test_sessions(self):
        self.project(); self.runop('session.start',{'project':'demo','objective':'test'},True); state=self.runop('session.status',{'project':'demo'}); self.assertEqual(state['active']['objective'],'test')
        self.runop('session.end',{'project':'demo','summary':'verified','next':'continue','changed':['src/a.py']},True); self.assertEqual(self.runop('session.status',{'project':'demo'})['completed_count'],1)
    def test_knowledge_context(self):
        self.project(); (self.w/'projects/demo/docs/note.md').write_text('# Collector\nReliable pipeline')
        self.runop('knowledge.index',{'projects':['demo']},True); hits=self.runop('knowledge.search',{'query':'pipeline','scope_project':'demo'})['hits']; self.assertEqual(len(hits),1)
        self.assertEqual(self.runop('knowledge.show',{'id':hits[0]['id']})['record']['title'],'Collector'); self.assertIn('evidence',self.runop('context',{'project':'demo','task':'pipeline'}))
    def test_workflow_approval(self):
        self.runop('init',confirm=True); definition={'schema':1,'name':'create-demo','inputs':['project'],'steps':[{'id':'create','action':'project.new','args':{'name':{'input':'project'},'template':'standard'},'approval':True}]}
        p=Path(self.tmp.name)/'workflow.json'; p.write_text(json.dumps(definition)); execute(parser().parse_args(['--workspace',str(self.w),'workflow','register',str(p)]))
        plan=self.runop('workflow.plan',{'name':'create-demo','inputs':'{"project":"demo"}'}); self.assertTrue(plan['dry_run']); self.assertFalse((self.w/'projects/demo').exists())
        run=self.runop('workflow.run',{'name':'create-demo','inputs':'{"project":"demo"}'},True); self.assertEqual(run['status'],'waiting_approval'); digest=run['steps']['create']['approval_sha256']; args={'id':run['id'],'step':'create','sha256':digest,'reviewer':'Test','notes':'Fixture reviewed'}
        self.api('workflow.approve',args,False,400); self.api('workflow.approve',dict(args,sha256='0'*64),True,400); self.runop('workflow.approve',args,True); self.assertFalse((self.w/'projects/demo').exists()); self.assertEqual(self.runop('workflow.resume',{'id':run['id']},True)['status'],'succeeded')
    def test_agents_and_task_review(self):
        self.project(); self.runop('agent.register',{'name':'researcher','role':'Research','projects':['demo'],'capabilities':['research']},True); task=self.runop('task.delegate',{'project':'demo','capability':'research','objective':'Review','acceptance':'Evidence','agent':'researcher'},True); self.assertEqual(self.runop('task.list')['tasks'][0]['status'],'queued')
        result,_=execute(parser().parse_args(['--workspace',str(self.w),'task','claim','--agent','researcher','--id',task['id']])); self.assertNotIn(result['lease_token'],json.dumps(self.runop('task.show',{'id':task['id']}))); report=Path(self.tmp.name)/'report.json'; report.write_text(json.dumps({'summary':'test','evidence':['fixture'],'output':{'result':'test'}})); execute(parser().parse_args(['--workspace',str(self.w),'task','submit',task['id'],'--agent','researcher','--token',result['lease_token'],'--file',str(report)])); t=self.runop('task.show',{'id':task['id']}); self.assertEqual(t['status'],'submitted'); self.assertNotIn(result['lease_token'],json.dumps(t)); self.assertIn('report_sha256',t)
        self.runop('task.review',{'id':task['id'],'sha256':t['report_sha256'],'decision':'accept','reviewer':'Test','notes':'Fixture checked'},True); self.assertEqual(self.runop('task.show',{'id':task['id']})['status'],'accepted')
    def test_library_workflow(self):
        self.project(); (self.w/'projects/demo/docs/note.md').write_text('# Reusable note\nReviewed fixture')
        self.runop('asset.register',{'project':'demo','path':'docs/note.md','kind':'knowledge'},True); asset=self.runop('asset.list')['assets'][0]; item=self.runop('library.propose',{'asset_id':asset['id'],'name':'reusable-note','description':'Reusable fixture','license':'Self authored','requirements':'None'},True)['item']; self.runop('library.approve',{'id':item['id'],'sha256':item['sha256'],'reviewer':'Test','notes':'Fixture checked'},True); self.runop('library.promote',{'id':item['id']},True); self.assertEqual(self.runop('library.list')['items'][0]['status'],'promoted'); self.assertTrue(self.runop('library.verify')['ok'])
    def test_factory_http(self):
        self.project(); args={'name':'demo-idea','objective':'Build a demo','audience':'Fixture users'}
        self.api('factory.idea-add',args,False,400); self.runop('factory.idea-add',args,True)
        self.runop('factory.evaluate',{'name':'demo-idea','notes':'Fixture estimates'},True)
        self.runop('factory.create',{'name':'production','idea':'demo-idea','project':'demo'},True)
        t=self.runop('factory.delegate',{'name':'production'},True)['task']; self.assertEqual(t['status'],'queued')
        self.assertEqual(self.runop('factory.list')['productions'][0]['stage'],'discover')
        self.assertEqual(self.runop('factory.report',{'name':'production'})['reviewed_stages'],0)
        self.api('factory.inspect',{'name':'production','evidence':['README.md']},False,400)
    def test_mutation_confirmation_strict(self):
        self.api('init',confirm='true',code=400); self.assertFalse(self.w.exists())

if __name__=='__main__':unittest.main()
