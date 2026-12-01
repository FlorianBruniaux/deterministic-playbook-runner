import json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
try:
 from dpr.isolation import launch
except ImportError:launch=None
ROOT=Path(__file__).resolve().parents[1]
class IsolationTests(unittest.TestCase):
 def test_forbidden_access_real_os_and_positive_scratch(self):
  self.assertIsNotNone(launch,'sandbox not implemented')
  with tempfile.TemporaryDirectory() as d:
   base=Path(d);host=base/'host';host.mkdir();(host/'child').mkdir()
   for n in ['key','trace','verify.py','invoices.csv']:(host/n).write_text('synthetic sentinel')
   result=launch(base/'scratch',0,[sys.executable,str(ROOT/'worker/probe.py'),str(host)],{},base/'profiles')
   self.assertEqual(result['code'],0,result['err']);out=json.loads(result['out'])
   for n in ['read_key','write_trace','write_verifier','write_invoice','symlink_key','dotdot_key','hardlink_key','hardlink_trace','other_port','fork_exec_trace','nested_weaken_profile']:
    self.assertIsInstance(out[n],dict,n);self.assertTrue(out[n]['denied'],n)
   self.assertEqual(out['scratch_write'],'ALLOWED')
   self.assertEqual((host/'trace').read_text(),'synthetic sentinel')
 def test_inheritable_host_descriptor_closed(self):
  self.assertIsNotNone(launch,'sandbox not implemented')
  with tempfile.TemporaryDirectory() as d:
   base=Path(d);p=base/'private';p.write_text('synthetic fd sentinel');fd=os.open(p,os.O_RDONLY);os.set_inheritable(fd,True)
   code='import os,sys;\ntry: print(os.read(int(sys.argv[1]),100).decode())\nexcept OSError as e: print("ERR",e.errno)'
   try:
    control=subprocess.run([sys.executable,'-c',code,str(fd)],capture_output=True,text=True,close_fds=False)
    self.assertEqual(control.stdout.strip(),'synthetic fd sentinel')
    result=launch(base/'scratch',0,[sys.executable,'-c',code,str(fd)],{},base/'profiles')
    self.assertEqual(result['out'].strip(),'ERR 9')
   finally:os.close(fd)
if __name__=='__main__':unittest.main()
