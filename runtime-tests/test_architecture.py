"""Architecture and concurrency regressions, using disposable workspaces."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from paios_core.locking import workspace_lock
from paios_core.storage import JsonStore

class ArchitectureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.w = Path(self.tmp.name) / 'workspace'
        self.cli('init')
        self.cli('project', 'new', 'demo')

    def cli(self, *args, ok=True):
        p = subprocess.run([sys.executable, str(ROOT/'paios.py'), '--workspace', str(self.w), '--json', *args], capture_output=True, text=True, timeout=20)
        if ok:
            self.assertEqual(p.returncode, 0, p.stderr)
        return p

    def test_module_entrypoint(self):
        p = subprocess.run([sys.executable,'-m','paios_core','--version'],cwd=ROOT,capture_output=True,text=True,timeout=10)
        self.assertEqual((p.returncode,p.stdout.strip()),(0,'7.0.0'))

    def test_lock_timeout_and_recovery(self):
        with workspace_lock(self.w):
            p = self.cli('--lock-timeout','0.1','session','start','demo','--objective','busy',ok=False)
            self.assertEqual(p.returncode,1)
            self.assertIn('lock timed out',p.stderr)
            self.assertIsNone(json.loads(self.cli('session','status','demo').stdout)['active'])
        self.cli('session','start','demo','--objective','available')

    def test_concurrent_session_start(self):
        def start(i):
            return self.cli('session','start','demo','--objective',str(i),ok=False)
        with ThreadPoolExecutor(max_workers=6) as pool:
            results=list(pool.map(start,range(6)))
        self.assertEqual(sum(p.returncode==0 for p in results),1)
        self.assertTrue(all('already active' in p.stderr for p in results if p.returncode))

    def test_concurrent_asset_registration(self):
        for i in range(10):
            (self.w/'projects/demo/src'/f'{i}.py').write_text('pass')
        def register(i):
            return self.cli('asset','register','demo',f'src/{i}.py','--kind','code')
        with ThreadPoolExecutor(max_workers=5) as pool:
            list(pool.map(register,range(10)))
        data=json.loads(self.cli('asset','list').stdout)['assets']
        self.assertEqual(len(data),10)
        self.assertEqual(len({x['id'] for x in data}),10)

    def test_duplicate_project_race(self):
        def create(i):
            return self.cli('project','new','race',ok=False)
        with ThreadPoolExecutor(max_workers=4) as pool:
            results=list(pool.map(create,range(4)))
        self.assertEqual(sum(p.returncode==0 for p in results),1)
        self.assertTrue((self.w/'projects/race/.paios/project.json').is_file())

    def test_lock_release_on_process_exit(self):
        # os._exit bypasses Python cleanup: the kernel must release the advisory lock.
        script='from paios_core.locking import workspace_lock; from pathlib import Path; import os,sys; lock=workspace_lock(Path(sys.argv[1])); lock.__enter__(); os._exit(0)'
        p=subprocess.run([sys.executable,'-c',script,str(self.w)],cwd=ROOT,capture_output=True,timeout=10)
        self.assertEqual(p.returncode,0,p.stderr)
        self.cli('--lock-timeout','0.2','session','start','demo','--objective','recovered')

    def test_store_preserves_previous_data_on_serialization_failure(self):
        p=self.w/'.paios/example.json'; s=JsonStore(); s.write(p,{'x':1})
        with self.assertRaises(TypeError): s.write(p,{'x':object()})
        self.assertEqual(s.read(p),{'x':1})

    def test_lock_symlink(self):
        p=self.w/'.paios/runtime.lock'; p.unlink()
        target=Path(self.tmp.name)/'outside'; target.write_text('keep')
        try: p.symlink_to(target)
        except (OSError,NotImplementedError): self.skipTest('Symlinks unavailable')
        result=self.cli('session','start','demo','--objective','no',ok=False)
        self.assertNotEqual(result.returncode,0)
        self.assertEqual(target.read_text(),'keep')

    def test_bad_lock_timeout(self):
        for val in ('nan','inf','-1'):
            self.assertNotEqual(self.cli('--lock-timeout',val,'init',ok=False).returncode,0)

    def test_read_only_commands_do_not_create_lock(self):
        p=self.w/'.paios/runtime.lock'; p.unlink()
        for args in [('doctor',),('config',),('project','list'),('context','demo'),('asset','list')]:
            self.cli(*args)
        self.assertFalse(p.exists())

if __name__ == '__main__': unittest.main()
