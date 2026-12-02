"""Task-specific context regression tests."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from paios_core.cli import main
from paios_core import knowledge as k

class RetrievalTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.w=Path(tmp.name)/'workspace with spaces'
        self.cli('init'); self.cli('project','new','demo'); self.cli('project','new','other')
    def cli(self,*args,ok=True):
        out,err=io.StringIO(),io.StringIO()
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
            rc=main(['--workspace',str(self.w),*args])
        if ok:
            self.assertEqual(rc,0,err.getvalue()); self.output=out.getvalue(); return json.loads(self.output)
        self.assertNotEqual(rc,0,out.getvalue()); self.assertFalse(out.getvalue()); return err.getvalue()
    def put(self,rel,text):
        p=self.w/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text,encoding='utf-8'); return p
    def index(self,*args): return self.cli('knowledge','index',*args)
    def pack(self,task='Build an orchid collector',*args): return self.cli('context','demo','--task',task,*args)
    def test_no_index_and_legacy(self):
        self.assertEqual(self.pack()['index']['status'],'not_indexed'); self.assertFalse((self.w/'.paios/knowledge.sqlite3').exists())
        self.assertIn('last_completed',self.cli('context','demo')['session'])
    def test_relevance_and_provenance(self):
        self.put('projects/demo/docs/alpha.md','# Orchid collector\nSource adapter design\nThird line')
        self.put('projects/demo/docs/zeta.md','# Orchid\nSingle keyword')
        self.put('projects/demo/docs/unrelated.md','watermelon unrelated')
        self.index('--all'); p=self.pack(); e=p['evidence']; self.assertEqual(len(e),2)
        self.assertTrue(e[0]['path'].endswith('alpha.md')); self.assertEqual(e[0]['source_status'],'document_hash_matched'); self.assertEqual(e[0]['line_start'],1); self.assertIn('Source adapter',e[0]['excerpt']); self.assertGreater(e[0]['score'],e[1]['score'])
    def test_scope_and_global(self):
        self.put('projects/demo/docs/a.md','orchid collector'); self.put('projects/other/docs/b.md','orchid collector foreign'); self.put('knowledge/c.md','orchid collector global')
        self.index('--all'); self.assertEqual({e['project'] for e in self.pack()['evidence']},{'demo'})
        self.assertEqual({e['project'] for e in self.pack('orchid collector','--include-project','other')['evidence']},{'demo','other'})
        self.assertEqual({e['project'] for e in self.pack('orchid collector','--include-global')['evidence']},{'demo',None})
    def test_scope_incomplete(self):
        self.index('--project','other'); p=self.pack(); self.assertFalse(p['index']['scope_complete']); self.assertEqual(p['evidence'],[])
    def test_stale_and_deleted(self):
        p=self.put('projects/demo/docs/a.md','orchid collector stale'); q=self.put('projects/demo/docs/b.md','orchid collector deleted'); self.index('--all'); p.write_text('changed'); q.unlink()
        r=self.pack(); self.assertEqual(r['evidence'],[]); self.assertEqual(r['omitted']['stale_or_unavailable'],2); self.assertNotIn('orchid collector stale',self.output)
    def test_secret_after_index_and_ignore_changes(self):
        p=self.put('projects/demo/docs/a.md','orchid collector'); self.index('--all'); p.write_text('orchid collector password = verysecret1234')
        self.assertEqual(self.pack()['evidence'],[]); self.put('.paios/knowledge-ignore.txt','projects/demo/docs/a.md'); self.cli('context','demo','--task','orchid',ok=False)
    def test_symlink_replacement(self):
        p=self.put('projects/demo/docs/a.md','orchid collector'); self.index('--all'); target=self.put('outside.md','orchid collector'); p.unlink()
        try: p.symlink_to(target)
        except (OSError,NotImplementedError): self.skipTest('No symlink support')
        self.assertEqual(self.pack()['evidence'],[])
    def test_budget_and_unicode(self):
        for i in range(10): self.put(f'projects/demo/docs/{i}.md','orchid collector '+('č漢😀'*300))
        self.index('--all'); p=self.pack('orchid collector','--budget','2048'); self.assertLessEqual(len(self.output.encode('utf-8')),2048); self.assertGreater(p['omitted']['budget'],0)
        p=self.pack('orchid collector','--budget','12000','--limit','2'); self.assertLessEqual(len(self.output.encode('utf-8')),12000); self.assertEqual(len(p['evidence']),2); self.assertGreater(p['omitted']['limit'],0)
    def test_sessions_and_redaction(self):
        self.cli('session','start','demo','--objective','orchid development'); self.cli('session','end','demo','--summary','Finished draft','--next','verify','--blockers','password = abcdefghijk123')
        p=self.pack(); self.assertEqual(p['session']['summary'],'Finished draft'); self.assertIn('omitted',p['session']['blockers']); self.assertNotIn('abcdefghijk123',self.output)
        self.assertEqual(self.pack('orchid','--no-session')['session'],{'excluded':True})
    def test_asset_metadata_and_stale_text_asset(self):
        self.put('projects/demo/src/a.py','not indexed source'); self.cli('asset','register','demo','src/a.py','--kind','code','--description','orchid collector')
        f=self.put('projects/demo/docs/a.md','orchid collector'); self.cli('asset','register','demo','docs/a.md','--kind','knowledge','--description','orchid collector'); self.index('--all'); f.write_text('updated')
        p=self.pack(); self.assertEqual(len(p['evidence']),1); e=p['evidence'][0]; self.assertEqual(e['source_status'],'asset_metadata_matched_content_not_verified'); self.assertIn('asset_id',e); self.assertNotIn('not indexed source',self.output)
    def test_fallback(self):
        orig=k.create_schema
        self.put('projects/demo/docs/a.md','orchid collector')
        with patch.object(k,'create_schema',side_effect=lambda c:orig(c,force_fallback=True)): self.index('--all')
        p=self.pack(); self.assertEqual(p['index']['backend'],'fallback'); self.assertEqual(len(p['evidence']),1)
    def test_validation(self):
        for args in [('--task',''),('--task','***'),('--task','password = verysecret1234'),('--task','orchid','--budget','100'),('--task','orchid','--limit','31'),('--task','orchid','--include-project','../other'),('--limit','2')]: self.cli('context','demo',*args,ok=False)
    def test_readonly_and_corrupt_index(self):
        self.put('projects/demo/docs/a.md','orchid collector'); self.index('--all'); db=self.w/'.paios/knowledge.sqlite3'; before=db.read_bytes(); self.pack(); self.assertEqual(db.read_bytes(),before)
        db.write_bytes(b'broken'); self.cli('context','demo','--task','orchid',ok=False); self.assertEqual(db.read_bytes(),b'broken')

if __name__=='__main__': unittest.main()
