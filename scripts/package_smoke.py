"""Exercise a built wheel from an isolated import root with the real OS boundary."""
import json,os,subprocess,sys,tempfile,zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[1];wheel=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory(prefix='dpr-wheel-') as folder:
 base=Path(folder);lib=base/'site-packages';lib.mkdir()
 with zipfile.ZipFile(wheel) as archive:archive.extractall(lib)
 env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONPATH':str(lib)}
 def cli(*args):
  p=subprocess.run([sys.executable,'-m','dpr',*map(str,args)],cwd=base,env=env,capture_output=True,text=True,timeout=30)
  if p.returncode:raise AssertionError(p.stderr or p.stdout)
  return json.loads(p.stdout)
 source=root/'examples/document.md';digest=cli('compile',source)['plan_sha256'];trust=base/'trust';approval=cli('--trust',trust,'approve',source,'--expect',digest)['approval']
 result=cli('--trust',trust,'run',approval,root/'examples/document.txt','--run-dir',base/'run')
 assert result['verdict']['verdict']=='COMPLET',result
 assert (base/'run/notice.json').is_file()
 print(json.dumps({'wheel':wheel.name,'installed_cli':'COMPLET','public_payload_present':all((lib/'worker'/n).is_file() for n in ['client.py','attack.py','probe.py'])}))
