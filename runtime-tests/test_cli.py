import json
import contextlib
import importlib.util
import io
from types import SimpleNamespace
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / 'paios.py'
spec = importlib.util.spec_from_file_location('paios_runtime', CLI)
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)

class CLITest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.w = Path(self.tmp.name) / 'workspace with spaces'

    def runcli(self,*args,ok=True):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = runtime.main(['--workspace',str(self.w),'--json',*args])
        p = SimpleNamespace(returncode=code, stdout=stdout.getvalue(), stderr=stderr.getvalue())
        if ok:
            self.assertEqual(p.returncode,0,p.stderr)
            return json.loads(p.stdout)
        self.assertNotEqual(p.returncode,0,p.stdout)
        return p

    def init(self):
        self.runcli('init')
    def project(self):
        self.init(); self.runcli('project','new','demo','--template','agentic')
    def test_init_idempotent(self):
        self.assertTrue(self.runcli('init')['created'])
        config=self.w/'.paios/config.json'; before=config.read_bytes()
        (self.w/'knowledge'/'note.md').write_text('keep')
        self.assertFalse(self.runcli('init')['created'])
        self.assertEqual(config.read_bytes(),before)
        self.assertEqual((self.w/'knowledge'/'note.md').read_text(),'keep')
        self.assertTrue(self.runcli('doctor')['ok'])
    def test_uninitialized(self):
        self.runcli('project','list',ok=False)
        self.assertFalse(json.loads(self.runcli('doctor',ok=False).stdout)['ok'])
        self.assertFalse(self.w.exists())
    def test_templates(self):
        self.init()
        for name in ('minimal','standard','agentic','commercial','research'):
            self.runcli('project','new',name,'--template',name)
            p=self.w/'projects'/name
            for f in ('README.md','AGENTS.md','STATUS.md','.paios/project.json'):
                self.assertTrue((p/f).is_file())
        self.assertTrue((self.w/'projects/commercial/business').is_dir())
        self.assertFalse((self.w/'projects/research/src').exists())
        self.assertTrue((self.w/'projects/agentic/traces').is_dir())
        self.assertEqual(len(self.runcli('project','list')['projects']),5)
    def test_duplicate_and_invalid_names(self):
        self.project()
        f=self.w/'projects/demo/README.md'; f.write_text('keep')
        for name in ('demo','../escape','CON','nul','a/b'):
            self.runcli('project','new',name,ok=False)
        self.assertEqual(f.read_text(),'keep')
        self.assertFalse((self.w/'escape').exists())
    def test_adopt(self):
        self.init(); p=self.w/'projects/legacy'; p.mkdir(); (p/'AGENTS.md').write_text('custom'); (p/'main.py').write_text('print(1)')
        self.runcli('project','adopt','legacy')
        self.assertEqual((p/'AGENTS.md').read_text(),'custom')
        self.assertEqual((p/'main.py').read_text(),'print(1)')
        self.assertFalse((p/'src').exists())
        self.assertEqual(self.runcli('project','show','legacy')['project']['origin'],'existing')
        self.runcli('project','adopt','legacy',ok=False)
    def test_session_cycle(self):
        self.project()
        self.runcli('session','end','demo','--summary','x','--next','y',ok=False)
        started=self.runcli('session','start','demo','--objective','build')['active']
        self.runcli('session','start','demo','--objective','another',ok=False)
        self.assertEqual(self.runcli('session','resume','demo')['active']['id'],started['id'])
        end=self.runcli('session','end','demo','--summary','draft made','--next','test it','--tests','not run','--changed-file','src/main.py')['ended']
        self.assertEqual(end['id'],started['id'])
        handoff=self.runcli('context','demo')
        self.assertIsNone(handoff['session']['active']); self.assertEqual(handoff['session']['last_completed']['next_action'],'test it')
        self.runcli('session','start','demo','--objective','next')
        self.assertEqual(self.runcli('session','status','demo')['completed_count'],1)
    def test_asset_registry(self):
        self.project(); p=self.w/'projects/demo/src/example.py'; p.write_text('pass')
        self.runcli('asset','register','demo','src/example.py','--kind','code')
        self.runcli('asset','register','demo','src/example.py','--kind','code',ok=False)
        self.runcli('asset','register','demo','../demo/src/example.py','--kind','code',ok=False)
        self.runcli('asset','register','demo','.paios/project.json','--kind','other',ok=False)
        self.assertTrue(self.runcli('asset','list')['assets'][0]['file_present'])
        self.assertEqual(self.runcli('asset','list','--name','other')['assets'],[])
        p.unlink(); self.assertFalse(self.runcli('asset','list')['assets'][0]['file_present'])
    def test_symlink(self):
        self.project(); p=self.w/'projects/demo/src/link.py'; outside=Path(self.tmp.name)/'outside'; outside.write_text('private')
        try: p.symlink_to(outside)
        except (OSError,NotImplementedError): self.skipTest('Symlinks unavailable')
        self.runcli('asset','register','demo','src/link.py','--kind','code',ok=False)
        self.assertEqual(outside.read_text(),'private')
    def test_corrupt_state_preserved(self):
        self.project(); p=self.w/'projects/demo/.paios/sessions.json'; p.write_text('broken')
        self.runcli('session','start','demo','--objective','test',ok=False)
        self.assertEqual(p.read_text(),'broken')
        self.assertFalse(json.loads(self.runcli('doctor',ok=False).stdout)['ok'])
    def test_config(self):
        self.init(); self.assertEqual(self.runcli('config')['workspace'],str(self.w.resolve()))
    def test_directory_conflict(self):
        self.w.mkdir(); (self.w/'projects').write_text('keep')
        self.runcli('init',ok=False)
        self.assertEqual((self.w/'projects').read_text(),'keep')
        self.assertFalse((self.w/'.paios').exists())
    def test_empty_session(self):
        self.project(); self.runcli('session','start','demo','--objective',' ',ok=False)
        self.runcli('session','start','demo','--objective','valid')
        self.runcli('session','end','demo','--summary',' ','--next','ok',ok=False)
        self.assertIsNotNone(self.runcli('session','status','demo')['active'])

if __name__ == '__main__': unittest.main()
