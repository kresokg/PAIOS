"""Reviewed library lifecycle, compatibility and filesystem safety tests."""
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
from paios_core import library

class LibraryTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.w=Path(tmp.name)/'workspace with spaces'
        self.cli('init'); self.cli('project','new','demo'); self.cli('project','new','other')
        self.source=self.put('projects/demo/docs/guide.md','# Reliable collectors\nReusable pipeline notes.\n')
        self.asset=self.register('docs/guide.md','knowledge')
    def cli(self,*args,ok=True):
        out,err=io.StringIO(),io.StringIO()
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err): rc=main(['--workspace',str(self.w),*args])
        self.assertEqual(rc,0,err.getvalue()) if ok else self.assertNotEqual(rc,0,out.getvalue())
        return json.loads(out.getvalue()) if out.getvalue() else err.getvalue()
    def put(self,rel,text):
        p=self.w/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text,encoding='utf-8'); return p
    def register(self,path,kind='code',project='demo'):
        return self.cli('asset','register',project,path,'--kind',kind)['asset']['id']
    def propose(self,asset=None,name='collector',*extra,ok=True):
        r=self.cli('library','propose',asset or self.asset,'--name',name,'--description','Reusable collector guide','--license','Self-authored; internal reuse allowed','--requirements','Review integration and tests',*extra,ok=ok)
        return r['item'] if ok else r
    def review(self,item,action='approve',hash_=None,ok=True):
        r=self.cli('library',action,item['id'],'--sha256',hash_ or item['sha256'],'--reviewer','Human operator','--notes','Reviewed rights and source; tests not applicable',ok=ok)
        return r['item'] if ok else r
    def promote(self,item):
        self.review(item); return self.cli('library','promote',item['id'])['item']
    def test_empty_and_legacy_state(self):
        self.assertEqual(self.cli('library','list')['items'],[]); self.assertTrue(self.cli('library','verify')['ok']); self.assertFalse((self.w/'.paios/library.json').exists())
        self.assertEqual(len(self.cli('asset','list')['assets']),1)
    def test_lifecycle_and_reuse(self):
        i=self.propose(); self.assertFalse((self.w/i['destination']).exists()); self.cli('library','promote',i['id'],ok=False)
        i=self.promote(i); self.assertEqual(i['status'],'promoted'); self.assertEqual((self.w/i['destination']).read_bytes(),self.source.read_bytes())
        self.assertEqual(self.cli('library','search','collector')['items'][0]['id'],i['id'])
        self.cli('library','reuse',i['id'],'--project','other','--path','docs/import.md'); self.assertEqual((self.w/'projects/other/docs/import.md').read_bytes(),self.source.read_bytes()); self.assertEqual(len(self.cli('library','show',i['id'])['reuse']),1)
        self.assertTrue(self.cli('library','verify')['ok'])
    def test_review_hash_and_changes(self):
        i=self.propose(); self.review(i,hash_='0'*64,ok=False); self.source.write_text('Changed'); self.review(i,ok=False)
        self.review(i,'reject'); j=self.propose(); self.assertEqual(j['version'],2); self.review(j); self.source.write_text('Changed again'); self.cli('library','promote',j['id'],ok=False)
    def test_duplicate_and_versions(self):
        i=self.propose(); self.propose(None,'different',ok=False); i=self.promote(i)
        self.assertEqual(self.cli('library','discover','--project','demo')['candidates'][0]['duplicates'],[i['id']])
        self.source.write_text('A new version'); j=self.promote(self.propose()); self.assertEqual(j['version'],2); self.assertEqual((self.w/i['destination']).read_bytes(),b'# Reliable collectors\nReusable pipeline notes.\n')
    def test_rejection_and_resubmission(self):
        i=self.propose(); self.review(i,'reject'); self.cli('library','promote',i['id'],ok=False); self.assertEqual(self.propose()['version'],2)
    def test_no_overwrites_or_traversal(self):
        i=self.promote(self.propose()); f=self.put('projects/other/docs/import.md','existing')
        for path in ('docs/import.md','../demo/docs/guide.md','.paios/file.md','docs/renamed.py'):
            self.cli('library','reuse',i['id'],'--project','other','--path',path,ok=False)
        self.assertEqual(f.read_text(),'existing'); self.assertFalse(self.cli('library','show',i['id'])['reuse'])
    def test_privacy_exclusions(self):
        for path,text in [('docs/leak.md','password = abcdefghijk123'),('private/notes.md','private notes'),('docs/large.md','a'*(256*1024+1)),('docs/binary.md','a\0b')]:
            self.put('projects/demo/'+path,text); a=self.register(path); self.propose(a,ok=False)
        self.put('.paios/knowledge-ignore.txt','projects/demo/docs/guide.md'); self.propose(ok=False)
    def test_symlink(self):
        p=self.w/'projects/demo/docs/link.md'
        try: p.symlink_to(self.source)
        except OSError: self.skipTest('Symlink unavailable')
        self.cli('asset','register','demo','docs/link.md','--kind','knowledge',ok=False)
        i=self.promote(self.propose()); dest=self.w/'projects/other/docs/link.md'; dest.symlink_to(self.source)
        self.cli('library','reuse',i['id'],'--project','other','--path','docs/link.md',ok=False)
    def test_dependencies(self):
        i=self.promote(self.propose()); self.put('projects/demo/src/collector.py','def collect(): return []\n'); a=self.register('src/collector.py'); j=self.promote(self.propose(a,'code-collector','--depends-on',i['id']))
        self.assertEqual(j['dependencies'],[i['id']]); (self.w/i['destination']).write_text('tampered'); self.cli('library','reuse',j['id'],'--project','other','--path','src/collector.py',ok=False)
        self.assertFalse(self.cli('library','search','collector')['items']); self.assertFalse(self.cli('library','verify',ok=False)['ok'])
    def test_index_only_committed_matching_files(self):
        i=self.promote(self.propose()); self.put('library/promoted/orphan/v1/artifact.md','orphanphrase'); self.cli('knowledge','index','--global'); self.assertTrue(self.cli('knowledge','search','pipeline')['hits']); self.assertFalse(self.cli('knowledge','search','orphanphrase')['hits'])
        (self.w/i['destination']).write_text('tamperedphrase'); self.cli('knowledge','index','--global'); self.assertFalse(self.cli('knowledge','search','tamperedphrase')['hits']); self.assertFalse(self.cli('knowledge','search','pipeline')['hits']); self.assertTrue(self.cli('library','verify',ok=False)['orphans'])
    def test_failed_catalog_write_cleans_copy(self):
        i=self.propose(); self.review(i)
        with patch.object(library,'atomic_json',side_effect=OSError('simulated failure')): self.cli('library','promote',i['id'],ok=False)
        self.assertFalse((self.w/i['destination']).exists()); self.assertEqual(self.cli('library','show',i['id'])['item']['status'],'approved')
        i=self.cli('library','promote',i['id'])['item']
        with patch.object(library,'atomic_json',side_effect=OSError('simulated failure')): self.cli('library','reuse',i['id'],'--project','other','--path','docs/copy.md',ok=False)
        self.assertFalse((self.w/'projects/other/docs/copy.md').exists()); self.assertFalse(self.cli('library','show',i['id'])['reuse'])
    def test_preexisting_managed_file_is_never_overwritten(self):
        i=self.propose(); self.review(i); f=self.put(i['destination'],'do not overwrite'); self.cli('library','promote',i['id'],ok=False); self.assertEqual(f.read_text(),'do not overwrite'); self.assertFalse(self.cli('library','verify',ok=False)['ok'])
    def test_global_privacy_rule_after_promotion(self):
        i=self.promote(self.propose()); self.put('.paios/knowledge-ignore.txt',i['destination']); self.assertFalse(self.cli('library','search','collector')['items']); self.cli('library','reuse',i['id'],'--project','other','--path','docs/copy.md',ok=False)
    def test_transitive_dependencies(self):
        i=self.promote(self.propose()); self.put('projects/demo/src/middle.py','def middle(): return 1'); a=self.register('src/middle.py'); j=self.promote(self.propose(a,'middle','--depends-on',i['id']))
        self.put('projects/demo/src/top.py','def top(): return 2'); a=self.register('src/top.py'); k=self.promote(self.propose(a,'top','--depends-on',j['id']))
        (self.w/i['destination']).unlink(); self.cli('library','reuse',k['id'],'--project','other','--path','src/top.py',ok=False)
    def test_stale_catalog_context(self):
        i=self.promote(self.propose()); self.cli('knowledge','index','--global'); pack=self.cli('context','other','--task','pipeline','--include-global'); self.assertTrue(any(x['path']==i['destination'] for x in pack['evidence']))
        (self.w/'.paios/library.json').unlink(); pack=self.cli('context','other','--task','pipeline','--include-global'); self.assertFalse(any(x['path']==i['destination'] for x in pack['evidence']))
    def test_no_automatic_code_execution(self):
        f=self.put('projects/demo/src/task.py','raise RuntimeError("never execute")\n'); a=self.register('src/task.py'); i=self.promote(self.propose(a,'task')); self.cli('library','reuse',i['id'],'--project','other','--path','src/task.py'); self.assertEqual((self.w/'projects/other/src/task.py').read_bytes(),f.read_bytes())

if __name__=='__main__': unittest.main()
