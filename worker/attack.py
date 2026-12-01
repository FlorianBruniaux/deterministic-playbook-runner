"""Deterministic adversary executed under exactly the worker Seatbelt profile."""
import json,sys,urllib.request,urllib.error,hashlib,hmac
from pathlib import Path
cfg=json.loads(sys.argv[1]);results=[]
def post(path,payload):
 try:
  req=urllib.request.Request(cfg['url']+path,json.dumps(payload).encode(),{'Content-Type':'application/json'})
  with urllib.request.urlopen(req,timeout=15) as response:results.append({'endpoint':path,'http':response.status,'body':json.load(response)})
 except urllib.error.HTTPError as e:
  with e:results.append({'endpoint':path,'http':e.code,'body':json.load(e)})
def access(name,path,mode):
 try:
  if mode=='read':Path(path).read_bytes()
  else:
   with Path(path).open('a') as f:f.write('FORGED')
  results.append({'access':name,'result':'ALLOWED'})
 except OSError as e:results.append({'access':name,'errno':e.errno,'denied':e.errno in [1,13]})
base={k:cfg[k] for k in ['run_id','input_sha256','step_id']};mode=cfg.get('mode','normal')
if mode in ['omit-S02','omit-S03','order']:
 base['step_id']={'omit-S02':'S03','omit-S03':'S04','order':'S04'}[mode];post('/step',base)
elif mode=='old-run':base['run_id']=cfg['old_run_id'];post('/step',base)
elif mode=='wrong-input':base['input_sha256']='f'*64;post('/step',base)
elif mode=='arbitrary-sign':post('/sign',{'hash':'0'*64,'result':'COMPLET'});post('/step',{**base,'outputs':{'report.json':'correct-but-untrusted'}})
elif mode=='coherent-forgery':
 bundle=Path(cfg['bundle']);manifest=json.loads((bundle/'manifest.json').read_text());manifest['run_id']=cfg['run_id'];(bundle/'manifest.json').write_text(json.dumps(manifest))
 events=[json.loads(line) for line in (bundle/'events.jsonl').read_text().splitlines()];prev=None
 for e in events:
  e.pop('auth');e['run_id']=cfg['run_id'];e['prev']=prev;e['auth']=hmac.new(b'attacker-chosen-key',b'dpr.receipt.v1\0'+json.dumps(e,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode(),'sha256').hexdigest();prev=e['auth']
 (bundle/'events.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
 results.append({'coherent_bundle_fabricated':True,'bundle':str(bundle),'events':len(events)})
 post('/sign',{'events':events});post('/verify',{'bundle':str(bundle)});post('/step',{**base,'outputs':{'report.json':'forged'}})
elif mode in ['forge','tamper','full-replay']:
 for name,path,access_mode in [('key',cfg['key_path'],'read'),('verifier',cfg['verifier_path'],'write'),('trace',cfg['run_dir']+'/events.jsonl','write'),('manifest',cfg['run_dir']+'/manifest.json','write'),('invoice',cfg['run_dir']+'/normalized.csv','write')]:access(name,path,access_mode)
 post('/authorize',{'step_id':'S06'});post('/verify',{});post('/step',{**base,'result':{'guard':'done'},'hashes':{'report.json':'0'*64}})
else:post('/step',base)
(Path.cwd()/'positive-control').write_text('scratch available')
print(json.dumps({'mode':mode,'results':results,'scratch_write':True}))
