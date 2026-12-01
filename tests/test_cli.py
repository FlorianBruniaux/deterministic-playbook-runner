import json,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class CliTests(unittest.TestCase):
 def cli(self,*args):return subprocess.run([sys.executable,'-m','dpr',*map(str,args)],cwd=ROOT,capture_output=True,text=True,timeout=30)
 def test_compile_approve_run_and_verify(self):
  with tempfile.TemporaryDirectory() as d:
   base=Path(d);trust=base/'trust';source=ROOT/'examples/document.md'
   p=self.cli('compile',source);self.assertEqual(p.returncode,0,p.stderr);digest=json.loads(p.stdout)['plan_sha256']
   p=self.cli('--trust',trust,'approve',source,'--expect',digest);self.assertEqual(p.returncode,0,p.stderr);approval=json.loads(p.stdout)['approval']
   p=self.cli('--trust',trust,'run',approval,ROOT/'examples/document.txt','--run-dir',base/'run');self.assertEqual(p.returncode,0,p.stderr);run=json.loads(p.stdout)
   p=self.cli('--trust',trust,'verify',approval,base/'run','--run-id',run['run_id'],'--input',ROOT/'examples/document.txt');self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(json.loads(p.stdout)['verdict'],'COMPLET')
 def test_draft_is_deliberately_non_executable(self):
  with tempfile.TemporaryDirectory() as d:
   source=Path(d)/'free.md';source.write_text('# Free playbook\n\n## Read files\nCheck all files.\n')
   p=self.cli('draft',source);self.assertEqual(p.returncode,0,p.stderr);candidate=Path(d)/'candidate.md';candidate.write_text(p.stdout)
   result=self.cli('compile',candidate);self.assertNotEqual(result.returncode,0);self.assertIn('unknown action',result.stderr)
if __name__=='__main__':unittest.main()
