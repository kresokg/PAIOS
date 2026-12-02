"""Knowledge service regression, privacy and recovery tests."""
import contextlib
import hashlib
import io
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from paios_core.cli import main
from paios_core import knowledge as k
from paios_core.locking import workspace_lock

class KnowledgeTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.w=Path(self.tmp.name)/'workspace with spaces'
        self.cli('init'); self.cli('project','new','demo'); self.cli('project','new','other')
        self.db=self.w/'.paios/knowledge.sqlite3'
    def cli(self,*args,ok=True):
        out,err=io.StringIO(),io.StringIO()
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
            rc=main(['--workspace',str(self.w),'--json',*args])
        if ok:
            self.assertEqual(rc,0,err.getvalue()); return json.loads(out.getvalue())
        self.assertNotEqual(rc,0,out.getvalue()); return err.getvalue()
    def put(self,rel,content):
        f=self.w/rel; f.parent.mkdir(parents=True,exist_ok=True)
        f.write_bytes(content) if isinstance(content,bytes) else f.write_text(content,encoding='utf-8'); return f
    def index(self,*args): return self.cli('knowledge','index',*args)
    def search(self,q,*args): return self.cli('knowledge','search',q,*args)['hits']
    def test_explicit_scope_and_read_only(self):
        self.assertFalse(self.cli('knowledge','status')['exists'])
        self.cli('knowledge','index',ok=False)
        self.cli('knowledge','search','test',ok=False)
        self.assertFalse(self.db.exists())
    def test_search_provenance(self):
        f=self.put('projects/demo/docs/note.md','# Vector search\nOrchid database indexing')
        self.index('--project','demo'); hits=self.search('orchid database')
        self.assertEqual(len(hits),1); h=hits[0]
        self.assertEqual(h['path'],'projects/demo/docs/note.md'); self.assertEqual(h['project'],'demo')
        self.assertEqual(h['category'],'docs'); self.assertEqual(h['hash'],hashlib.sha256(f.read_bytes()).hexdigest())
        self.assertIn('Orchid',self.cli('knowledge','show',h['id'])['record']['preview'])
        self.assertEqual(self.search('orchid missing'),[])
    def test_incremental_modify_delete_rename(self):
        f=self.put('projects/demo/docs/note.md','oldword'); self.index('--project','demo'); first=self.search('oldword')[0]
        report=self.index('--project','demo'); self.assertEqual(report['counts']['updated'],0); self.assertEqual(report['counts']['unchanged'],4)
        f.write_text('newword'); report=self.index('--project','demo'); self.assertEqual(report['counts']['updated'],1)
        self.assertEqual(self.search('oldword'),[]); self.assertEqual(self.search('newword')[0]['id'],first['id'])
        f.rename(f.with_name('renamed.md')); report=self.index('--project','demo'); self.assertEqual(report['counts']['removed'],1); self.assertEqual(report['counts']['added'],1)
        self.assertTrue(self.search('newword')[0]['path'].endswith('renamed.md')); f.with_name('renamed.md').unlink(); self.index('--project','demo'); self.assertEqual(self.search('newword'),[])
    def test_scope_and_global(self):
        self.put('projects/demo/docs/d.md','crossword'); self.put('projects/other/docs/d.md','crossword'); self.put('knowledge/d.md','crossword'); self.put('projects/unregistered/note.md','crossword'); self.put('archive/note.md','crossword')
        self.index('--project','demo'); self.assertEqual(len(self.search('crossword')),1)
        self.index('--global'); self.assertEqual([x['project'] for x in self.search('crossword')],[None])
        self.index('--all'); self.assertEqual(len(self.search('crossword')),3); self.assertEqual(len(self.search('crossword','--project','other')),1)
    def test_privacy_exclusions(self):
        for path in ('private/a.md','.hidden/a.md','docs/passwords.txt','docs/.env','docs/secret.md','node_modules/a.md','docs/credentials/a.md','docs/custom.md'):
            self.put('projects/demo/'+path,'hiddenword')
        self.put('projects/demo/docs/unsafe.md','api_key = abcdefghijklmnop hiddenword')
        self.put('projects/demo/docs/big.md',b'x'*(k.MAX_BYTES+1)); self.put('projects/demo/docs/binary.txt',b'\xff'); self.put('projects/demo/src/no.py','hiddenword')
        self.put('.paios/knowledge-ignore.txt','projects/demo/docs/custom.md\n')
        r=self.index('--project','demo'); self.assertEqual(self.search('hiddenword'),[]); self.assertEqual(r['counts']['oversize_files'],1); self.assertEqual(r['counts']['non_utf8_files'],1)
        self.assertGreater(r['counts']['excluded_directories'],0)
    def test_changed_ignore_blocks_old_search(self):
        self.put('projects/demo/docs/note.md','privateword'); self.index('--project','demo'); self.assertEqual(len(self.search('privateword')),1)
        self.put('.paios/knowledge-ignore.txt','projects/demo/docs/note.md\n'); self.cli('knowledge','search','privateword',ok=False)
        self.index('--project','demo'); self.assertEqual(self.search('privateword'),[])
    def test_symlinks(self):
        out=Path(self.tmp.name)/'outside'; out.mkdir(); (out/'note.md').write_text('externalword')
        try:
            (self.w/'projects/demo/docs/link.md').symlink_to(out/'note.md'); (self.w/'projects/demo/linked').symlink_to(out,target_is_directory=True)
        except (OSError,NotImplementedError): self.skipTest('Symlinks unavailable')
        self.index('--project','demo'); self.assertEqual(self.search('externalword'),[])
    def test_assets_and_missing(self):
        f=self.put('projects/demo/src/tool.py','sourceonlyword')
        self.cli('asset','register','demo','src/tool.py','--kind','code','--description','reusable orchid collector')
        self.index('--project','demo'); hits=self.search('orchid','--kind','asset'); self.assertEqual(len(hits),1); self.assertTrue(hits[0]['asset_id']); self.assertEqual(self.search('sourceonlyword'),[])
        f.unlink(); self.index('--project','demo'); self.assertEqual(self.search('orchid'),[])
    def test_sensitive_asset_reference(self):
        self.put('projects/demo/docs/note.md','api_key = abcdefghijklmnop')
        self.cli('asset','register','demo','docs/note.md','--kind','knowledge','--description','sensitiveword')
        self.index('--project','demo'); self.assertEqual(self.search('sensitiveword'),[])
    def test_corrupt_index_rebuild(self):
        f=self.put('projects/demo/docs/note.md','recoverword'); before=f.read_bytes(); self.index('--project','demo'); self.db.write_bytes(b'broken')
        self.cli('knowledge','search','recoverword',ok=False); self.cli('knowledge','index','--project','demo',ok=False); self.assertEqual(self.db.read_bytes(),b'broken')
        self.cli('knowledge','rebuild','--project','demo'); self.assertEqual(len(self.search('recoverword')),1); self.assertEqual(f.read_bytes(),before)
    def test_rollback_on_scan_failure(self):
        self.put('projects/demo/docs/note.md','stableword'); self.index('--project','demo'); self.put('projects/demo/docs/note.md','changedword')
        with patch.object(k,'MAX_FILES',1):
            self.cli('knowledge','index','--project','demo',ok=False)
            self.cli('knowledge','rebuild','--project','demo',ok=False)
        self.assertEqual(len(self.search('stableword')),1); self.assertEqual(self.search('changedword'),[])
    def test_fallback(self):
        original=k.create_schema
        with patch.object(k,'create_schema',side_effect=lambda c:original(c,force_fallback=True)):
            self.put('knowledge/alpha.md','Fallback needle'); r=self.index('--global')
        self.assertEqual(r['backend'],'fallback'); self.assertEqual(len(self.search('fallback needle')),1)
        self.assertEqual(self.search('needle absent'),[])
    def test_search_bounds_and_literal_query(self):
        self.put('knowledge/alpha.md','alpha beta'); self.index('--global')
        for q in ('','***','x'*257,' '.join(['x']*17)):
            self.cli('knowledge','search',q,ok=False)
        self.cli('knowledge','search','alpha','--limit','101',ok=False)
        self.assertEqual(self.search('alpha OR missing'),[])
        self.assertEqual(len(self.search('alpha "beta"')),1)
    def test_no_canonical_changes_and_lock(self):
        config=self.w/'.paios/config.json'; meta=self.w/'projects/demo/.paios/project.json'; before=[p.read_bytes() for p in (config,meta)]
        self.index('--all'); self.assertEqual([p.read_bytes() for p in (config,meta)],before)
        with workspace_lock(self.w):
            self.cli('--lock-timeout','0','knowledge','index','--all',ok=False)
            self.assertTrue(self.cli('knowledge','status')['exists'])
    def test_db_symlink_refused(self):
        target=Path(self.tmp.name)/'other.sqlite'; target.write_bytes(b'untouched')
        try:self.db.symlink_to(target)
        except (OSError,NotImplementedError):self.skipTest('Symlinks unavailable')
        self.cli('knowledge','index','--all',ok=False); self.cli('knowledge','rebuild','--all',ok=False); self.assertEqual(target.read_bytes(),b'untouched')

if __name__=='__main__': unittest.main()
