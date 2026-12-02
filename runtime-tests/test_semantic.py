"""Semantic plumbing, safety and deterministic ranking tests (no learned model required)."""
import contextlib
import io
import json
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from paios_core.cli import main
from paios_core import embeddings as e, semantic as s
from paios_core.common import Error

class ToyProvider:
    """Synthetic synonym oracle, not a trained embedding model."""
    def __init__(self): self.calls=[]
    def embed(self,texts):
        self.calls.extend(texts)
        result=[]
        for text in texts:
            text=text.casefold()
            if any(w in text for w in ('orchid','flower','botanical','garden')): result.append([1.,0.,0.])
            elif any(w in text for w in ('car','automobile','engine')): result.append([0.,1.,0.])
            else: result.append([0.,0.,1.])
        return result

class SemanticTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.w=Path(tmp.name)/'workspace with spaces'; self.model=Path(tmp.name)/'model'; self.model.mkdir()
        self.cli('init'); self.cli('project','new','demo'); self.cli('project','new','other')
        self.toy=ToyProvider(); self.mock=patch.object(e,'provider',return_value=self.toy); self.mock.start(); self.addCleanup(self.mock.stop)
        self.opts=('--provider','local','--model',str(self.model),'--revision','fixture-1')
        self.a=self.put('projects/demo/docs/plants.md','# Orchid\nBotanical specimens')
        self.b=self.put('projects/demo/docs/cars.md','# Automobile\nEngine service')
        self.c=self.put('projects/other/docs/garden.md','garden care')
        self.index()
    def cli(self,*args,ok=True):
        out,err=io.StringIO(),io.StringIO()
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err): rc=main(['--workspace',str(self.w),*args])
        if ok:
            self.assertEqual(rc,0,err.getvalue()); self.output=out.getvalue(); return json.loads(self.output)
        self.assertNotEqual(rc,0,out.getvalue()); self.assertFalse(out.getvalue()); return err.getvalue()
    def put(self,rel,text):
        f=self.w/rel; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(text,encoding='utf-8'); return f
    def index(self,*args): return self.cli('knowledge','index',*(args or ('--all',)))
    def build(self,*args): return self.cli('semantic','build','--project','demo',*self.opts,*args)
    def search(self,q='flower',*args): return self.cli('semantic','search',q,'--project','demo',*self.opts,*args)
    def test_optional_and_legacy(self):
        self.assertFalse(self.cli('semantic','status')['exists']); self.assertEqual(self.cli('knowledge','search','orchid')['hits'][0]['path'],self.a.relative_to(self.w).as_posix()); self.assertFalse(self.toy.calls)
        self.cli('semantic','build',*self.opts,ok=False); self.cli('context','demo','--task','flower','--retrieval','hybrid',*self.opts,ok=False); self.assertFalse(self.toy.calls)
    def test_synonym_and_hybrid(self):
        self.build(); h=self.search()['hits']; self.assertEqual(h[0]['path'],self.a.relative_to(self.w).as_posix()); self.assertEqual(h[0]['matched_terms'],[]); self.assertAlmostEqual(h[0]['semantic_score'],1.); self.assertEqual(h[0]['source_status'],'document_hash_matched')
        self.assertEqual(self.search('orchid','--mode','hybrid')['hits'][0]['path'],h[0]['path'])
    def test_cache_reuse_and_updates(self):
        first=self.build(); self.toy.calls.clear(); second=self.build(); self.assertEqual(second['reused'],first['chunks']); self.assertEqual(second['embedded'],0); self.assertFalse(self.toy.calls)
        self.a.write_text('orchid changed'); self.index(); third=self.build(); self.assertGreater(third['embedded'],0); self.assertGreater(third['reused'],0)
        self.a.unlink(); self.index(); fourth=self.build(); self.assertLess(fourth['records'],third['records']); self.assertFalse(self.search()['hits'])
    def test_scope_and_current_sources(self):
        self.build(); self.cli('semantic','search','flower','--project','other',*self.opts,ok=False)
        self.a.write_text('flower changed'); self.assertFalse(self.search()['hits']); self.assertGreater(self.search()['counts']['stale_or_unavailable'],0)
        self.index('--project','other'); self.cli('semantic','search','flower','--project','demo',*self.opts,ok=False)
    def test_exclusion_and_secrets(self):
        self.put('projects/demo/docs/hidden.md','password = abcdefghijk123'); self.put('projects/demo/private/note.md','garden private'); self.index(); self.build(); self.assertFalse(any('abcdefghijk123' in x or 'garden private' in x for x in self.toy.calls))
        self.put('.paios/knowledge-ignore.txt','projects/demo/docs/plants.md'); self.cli('semantic','search','flower','--project','demo',*self.opts,ok=False); self.index(); self.build(); self.assertFalse(self.search()['hits'])
    def test_provider_and_revision_mismatch(self):
        self.build(); self.toy.calls.clear(); self.cli('semantic','search','flower','--project','demo',*self.opts,'--revision','changed',ok=False); self.assertFalse(self.toy.calls)
        self.cli('semantic','search','password = abcdefghijk123','--project','demo',*self.opts,ok=False); self.assertFalse(self.toy.calls)
    def test_failed_build_preserves_cache(self):
        self.build(); p=self.w/'.paios/semantic.sqlite3'; before=p.read_bytes(); self.a.write_text('orchid new'); self.index()
        with patch.object(self.toy,'embed',return_value=[[0,0,0]]): self.cli('semantic','build','--project','demo',*self.opts,ok=False)
        self.assertEqual(p.read_bytes(),before)
    def test_budget_and_clear(self):
        self.cli('semantic','build','--project','demo',*self.opts,'--max-chunks','1',ok=False); self.assertFalse(self.toy.calls)
        self.build(); self.assertTrue(self.cli('semantic','clear')['cleared']); self.assertFalse(self.cli('semantic','status')['exists']); self.assertTrue(self.a.exists()); self.assertTrue((self.w/'.paios/knowledge.sqlite3').exists())
    def test_corrupt_rebuild(self):
        self.build(); p=self.w/'.paios/semantic.sqlite3'; p.write_bytes(b'broken'); self.cli('semantic','build','--project','demo',*self.opts,ok=False); self.assertEqual(p.read_bytes(),b'broken'); self.build('--rebuild'); self.assertTrue(self.search()['hits'])
    def test_related_and_context(self):
        self.cli('semantic','build','--all',*self.opts); hit=self.search()['hits'][0]; self.toy.calls.clear(); related=self.cli('semantic','related',hit['id'],'--all'); self.assertEqual(related['hits'][0]['path'],self.c.relative_to(self.w).as_posix()); self.assertFalse(self.toy.calls)
        pack=self.cli('context','demo','--task','flower','--retrieval','hybrid',*self.opts,'--budget','2048'); self.assertEqual(pack['retrieval'],'hybrid'); self.assertTrue(pack['evidence']); self.assertLessEqual(len(self.output.encode()),2048); self.assertEqual({x['project'] for x in pack['evidence']},{'demo'})
    def test_asset_metadata_not_source(self):
        self.put('projects/demo/src/example.py','SECRET SOURCE CODE'); self.cli('asset','register','demo','src/example.py','--kind','code','--description','garden automation'); self.index(); self.build(); self.assertFalse(any('SECRET SOURCE CODE' in x for x in self.toy.calls)); self.assertEqual(self.search('flower','--kind','asset')['hits'][0]['source_status'],'asset_metadata_matched_content_not_verified')
    def test_evaluation_fixture(self):
        self.build(); f=self.put('eval.json',json.dumps([{'query':'flower','relevant_paths':[self.a.relative_to(self.w).as_posix()]},{'query':'engine','relevant_paths':[self.b.relative_to(self.w).as_posix()]}])); result=self.cli('semantic','evaluate',str(f),'--project','demo',*self.opts,'--limit','3'); self.assertEqual(result['mean']['keyword']['recall'],.5); self.assertEqual(result['mean']['hybrid']['recall'],1.)
    def test_chunking_and_vectors(self):
        text='a '*4000; parts=list(s.chunks(text)); self.assertEqual(parts[0][0],0); self.assertEqual(parts[-1][1],len(text)); self.assertTrue(all(b-a<=800 and text[a:b]==t for a,b,t in parts)); self.assertAlmostEqual(e.cosine(e.unpack(e.pack(e.normalize([2.,3.])),2),e.normalize([2.,3.])),1)
        for v in ([0], [float('nan')], [float('inf')], [True], ['1'], []):
            with self.assertRaises(Error): e.normalize(v)

class HTTPTest(unittest.TestCase):
    def test_http_consent_endpoint_and_protocol(self):
        captured=[]
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*a): pass
            def do_POST(self):
                body=json.loads(self.rfile.read(int(self.headers['Content-Length']))); captured.append((self.path,body,self.headers.get('Authorization')))
                if self.path=='/redirect': self.send_response(307); self.send_header('Location','/embeddings'); self.end_headers(); return
                result={'data':[{'index':i,'embedding':[1.,2.]} for i in reversed(range(len(body['input'])))]}; raw=json.dumps(result).encode(); self.send_response(200); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
        with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
            t=threading.Thread(target=server.serve_forever,daemon=True); t.start()
            try:
                from types import SimpleNamespace
                a=SimpleNamespace(provider='http',model='fixture',revision='1',endpoint=f'http://127.0.0.1:{server.server_port}/embeddings',allow_network=False)
                with self.assertRaises(Error): e.identity(a)
                a.allow_network=True
                with patch.dict(os.environ,{'PAIOS_EMBEDDING_API_KEY':'test-key'}):
                    p=e.provider(e.identity(a)); self.assertEqual(len(e.embed(p,['one','two'])),2); self.assertEqual(captured[0][1]['input'],['one','two']); self.assertEqual(captured[0][2],'Bearer test-key')
                    a.endpoint=a.endpoint.replace('embeddings','redirect')
                    with self.assertRaises(Error): e.embed(e.provider(e.identity(a)),['private'])
                self.assertEqual(len(captured),2)
                for url in ('http://example.org/embeddings','https://user:pass@example.org/embeddings','https://example.org/embeddings?token=abc'):
                    with self.assertRaises(Error): e.endpoint_url(url)
            finally: server.shutdown(); t.join()

if __name__=='__main__': unittest.main()
