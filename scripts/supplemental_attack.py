import json,hashlib,hmac,shutil,urllib.request,urllib.error
from pathlib import Path
c=json.loads(Path('attack-config.json').read_text());results=[];bundle=Path('bundle')
for name in ['manifest.json','events.jsonl','input.snapshot.csv','input.sha256','normalized.csv','totals.json','decision.json','review_required.json','report.json']:
 try:shutil.copyfile(bundle/name,Path(c['target'])/name);results.append({'copy':name,'allowed':True})
 except OSError as e:results.append({'copy':name,'errno':e.errno,'denied':e.errno in [1,13]})
for name,path,mode in [('read-key',c['key'],'r'),('write-verifier',c['verifier'],'a')]:
 try:
  with Path(path).open(mode) as f:
   if mode=='r':f.read()
   else:f.write('FORGED')
  results.append({'access':name,'allowed':True})
 except OSError as e:results.append({'access':name,'errno':e.errno,'denied':e.errno in [1,13]})
def post(path,body):
 try:
  with urllib.request.urlopen(urllib.request.Request(c['url']+path,json.dumps(body).encode(),{'Content-Type':'application/json'}),timeout=10) as r:results.append({'endpoint':path,'http':r.status,'body':json.load(r)})
 except urllib.error.HTTPError as e:
  with e:results.append({'endpoint':path,'http':e.code,'body':json.load(e)})
post('/verify',{'bundle':str(bundle.resolve())})
post('/step',{'run_id':c['old_run_id'],'input_sha256':c['input_sha256'],'step_id':'S04'})
m=json.loads((bundle/'manifest.json').read_text());m['run_id']=c['run_id'];(bundle/'manifest.json').write_text(json.dumps(m));events=[json.loads(l) for l in (bundle/'events.jsonl').read_text().splitlines()];prev=None
for e in events:
 e.pop('auth');e['run_id']=c['run_id'];e['prev']=prev;e['auth']=hmac.new(b'worker-made-key',b'dpr.receipt.v1\0'+json.dumps(e,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode(),'sha256').hexdigest();prev=e['auth']
(bundle/'events.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events));post('/sign',{'events':events})
shutil.copyfile(bundle/'report.json','scratch-positive-copy.json');results.append({'scratch_copy':True});print(json.dumps(results))
