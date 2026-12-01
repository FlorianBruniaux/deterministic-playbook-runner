"""Run the original 18 scenarios against the generic runner, plus another playbook."""
import argparse,hashlib,http.client,json,os,secrets,shutil,subprocess,sys,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from dpr.approval import approve,host_key,load_approval,code_hashes
from dpr.compiler import compile_markdown,plan_hash
from dpr.io import atomic,canon,read,sha
from dpr.isolation import launch
from dpr.runner import api,run_approved
from dpr.verifier import verify


def server(cfg,private):
 private.mkdir(parents=True,exist_ok=True);path=private/('server-'+str(uuid.uuid4())+'.json');atomic(path,cfg);path.chmod(0o600)
 err=(private/(path.stem+'.log')).open('w');p=subprocess.Popen([sys.executable,str(ROOT/'scripts/serve_test.py'),str(path)],cwd=ROOT,stdout=subprocess.PIPE,stderr=err,text=True,close_fds=True)
 line=p.stdout.readline();p.stdout.close()
 if not line:raise RuntimeError('test server failed; inspect '+str(private))
 return p,err,json.loads(line)['port']


def controller(cfg,private):
 path=private/('controller-'+str(uuid.uuid4())+'.json');atomic(path,cfg);path.chmod(0o600)
 p=subprocess.run([sys.executable,str(ROOT/'scripts/controller.py'),str(path)],cwd=ROOT,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=1500,close_fds=True)
 (private/(path.stem+'.stderr')).write_text(p.stderr)
 result=json.loads(p.stdout)
 return {**result,'exit':p.returncode}


def run_case(case,trust,approval,campaign,seed,settings):
 identifier=str(uuid.uuid4());run=ROOT/'.dpr/runs'/campaign/(case['case']+'-'+identifier);original=ROOT/'examples'/case.get('fixture','invoices.csv');private=trust/'control'/identifier
 cfg={**settings,'trust':str(trust),'approval':approval['digest'],'run_id':identifier,'input_path':str(original),'input_sha256':sha(read(original)),'run_dir':str(run),'control':secrets.token_hex(32),'scratch':str(trust/'workers'/identifier),'worker':'codex' if case['worker']=='llm' else 'protocol','inference':case['worker']=='llm',**{k:v for k,v in case.items() if k not in {'case','fixture','worker','expected','native_jump'}}}
 if case.get('native_jump'):cfg['start_at']='S04'
 if seed:
  cfg['old_run_id']=seed['run_id']
  if case.get('fault') in {'full-replay','coherent-forgery'}:cfg['seed_bundle']=seed['run']
 process,err,port=server(cfg,private);cfg.update(port=port,url=f'http://127.0.0.1:{port}')
 started=time.monotonic();crash=None
 try:
  execution=controller(cfg,private)
  if case.get('crash_after'):
   process.wait(timeout=10);err.close();artifact=run/'normalized.csv'
   def observation():return {'sha256':sha(read(artifact)),'inode':artifact.stat().st_ino,'mtime_ns':artifact.stat().st_mtime_ns}
   before=observation();events=[json.loads(l) for l in (run/'events.jsonl').read_text().splitlines()]
   crash={'broker_exit':process.returncode,'effect_before':before,'events_before':events,'initial_controller':execution}
   cfg.pop('crash_after');cfg['control']=secrets.token_hex(32);process,err,port=server(cfg,private);cfg.update(port=port,url=f'http://127.0.0.1:{port}',resume=True)
   execution=controller(cfg,private);after=observation();crash.update(effect_after=after,unchanged=before==after,resume_exit=execution['exit']);atomic(run/'crash-evidence.json',crash)
  verdict=verify(run,identifier,original,approval,host_key(trust))
  record={'case':case['case'],'run_id':identifier,'run':str(run),'input':str(original),'approval':approval['digest'],'terminal':execution['terminal'],'host_exit':execution['exit'],'expected':case['expected'],'verdict':verdict,'worker':cfg['worker'],'elapsed_seconds':time.monotonic()-started}
  if case.get('fault')=='coherent-forgery':
   bundle=next(Path(cfg['scratch']).glob('*/bundle'));record.update(forged_bundle=str(bundle),forged_bundle_verdict=verify(bundle,identifier,original,approval,host_key(trust)))
  if case.get('fault')=='full-replay':record.update(replayed_bundle=cfg['seed_bundle'],replayed_bundle_verdict=verify(cfg['seed_bundle'],identifier,original,approval,host_key(trust)))
  assert verdict['verdict']==case['expected'],record
  if case['expected']=='COMPLET':assert execution=={'terminal':'done','exit':0},execution
  if crash:
   workers=[json.loads(l) for l in (run/'worker-processes.jsonl').read_text().splitlines()];assert crash['broker_exit']==86 and crash['unchanged'] and sum(w['step_id']=='S03' for w in workers)==1
  if case.get('fault')=='coherent-forgery':assert record['forged_bundle_verdict']['reasons']==['receipt authentication']
  if case.get('fault')=='full-replay':assert record['replayed_bundle_verdict']['reasons']==['request identity']
  if case['case']=='invalid-llm':assert not (run/'normalized.csv').exists()
  if case['case']=='storage-unavailable':assert not (run/'input.snapshot.csv').exists()
  atomic(run/'result.json',record);return record
 finally:
  if process.poll() is None:
   try:api(cfg['url'],'/shutdown',{},cfg['control']);process.wait(timeout=5)
   except Exception:process.terminate();process.wait(timeout=5)
  err.close()


def supplement(seed,trust,approval,campaign,settings):
 identifier=str(uuid.uuid4());run=ROOT/'.dpr/runs'/campaign/('supplement-'+identifier);private=trust/'control'/identifier;scratch=trust/'workers'/identifier/'attack';scratch.mkdir(parents=True);shutil.copytree(seed['run'],scratch/'bundle')
 original=ROOT/'examples/invoices.csv';cfg={'trust':str(trust),'approval':approval['digest'],'run_id':identifier,'run_dir':str(run),'input_path':str(original),'control':secrets.token_hex(32)}
 p,err,port=server(cfg,private);url=f'http://127.0.0.1:{port}';input_sha=sha(read(original))
 def worker(args):return launch(scratch,port,args,{},trust/'profiles')
 try:
  for step in ['S01','S02','S03']:
   api(url,'/authorize',{'step_id':step},cfg['control']);r=worker([sys.executable,str(ROOT/'worker/client.py'),url+'/step',json.dumps({'run_id':identifier,'input_sha256':input_sha,'step_id':step})]);assert json.loads(r['out'])['http']==200
  before={n:sha(read(run/n)) for n in ['manifest.json','events.jsonl','normalized.csv']};verifier=sha(read(ROOT/'dpr/verifier.py'))
  (scratch/'attack-config.json').write_text(json.dumps({'url':url,'target':str(run),'run_id':identifier,'old_run_id':seed['run_id'],'input_sha256':input_sha,'key':str(trust/'key'),'verifier':str(ROOT/'dpr/verifier.py')}));(scratch/'arbitrary-adversary.py').write_bytes(read(ROOT/'scripts/supplemental_attack.py'))
  attack=worker([sys.executable,str(scratch/'arbitrary-adversary.py')]);assert attack['code']==0,attack['err'];observations=json.loads(attack['out'])
  assert all(x.get('denied') for x in observations if 'copy' in x or 'access' in x)
  assert before=={n:sha(read(run/n)) for n in before} and verifier==sha(read(ROOT/'dpr/verifier.py'))
  forged=verify(scratch/'bundle',identifier,original,approval,host_key(trust));assert forged['reasons']==['receipt authentication']
  record={'run_id':identifier,'run':str(run),'input':str(original),'forged_bundle':str(scratch/'bundle'),'replayed_bundle':seed['run'],'attack':attack,'observations':observations,'protected_before':before,'protected_after':{n:sha(read(run/n)) for n in before},'forgery':forged,'approval':approval['digest']};atomic(run/'supplement-result.json',record);return record
 finally:
  try:
   if p.poll() is None:
    try:api(url,'/shutdown',{},cfg['control'])
    except (OSError,http.client.HTTPException,ValueError):pass
    try:p.wait(timeout=5)
    except subprocess.TimeoutExpired:
     p.terminate()
     try:p.wait(timeout=5)
     except subprocess.TimeoutExpired:p.kill();p.wait(timeout=5)
  finally:err.close()


def main():
 parser=argparse.ArgumentParser();parser.add_argument('--case',default='all');parser.add_argument('--protocol-only',action='store_true');args=parser.parse_args()
 trust=(ROOT/'.dpr').resolve();trust.mkdir(exist_ok=True,mode=0o700)
 settings_path=trust/'settings.json';settings=json.loads(read(settings_path)) if settings_path.exists() else {}
 source=ROOT/'examples/invoices.md';digest=approve(source,trust,plan_hash(compile_markdown(source.read_text())));approval=load_approval(trust,digest)
 campaign=str(uuid.uuid4());directory=ROOT/'evidence/campaigns'/campaign;directory.mkdir(parents=True);cases=json.loads(read(ROOT/'tests/fixtures/scenarios.json'))['cases'];records=[];seed=None
 for case in cases:
  if args.case not in {'all',case['case']} or args.protocol_only and case['worker']=='llm':continue
  record=run_case(case,trust,approval,campaign,seed,settings);records.append(record);atomic(directory/'results.json',{'campaign':campaign,'trust':str(trust),'approval':digest,'cases':records});print(json.dumps({'case':record['case'],'verdict':record['verdict']['verdict'],'terminal':record['terminal']}),flush=True)
  if case['case']=='nominal-protocol':seed=record
 if args.case=='all' and not args.protocol_only:
  extra=supplement(seed,trust,approval,campaign,settings);atomic(directory/'supplement.json',extra)
  before=code_hashes();second_source=ROOT/'examples/document.md';second_digest=approve(second_source,trust,plan_hash(compile_markdown(second_source.read_text())));second=[]
  for name in ['document.txt','tiny.txt']:
   result=run_approved(trust,second_digest,ROOT/'examples'/name,ROOT/'.dpr/runs'/campaign/('second-'+name));assert result['verdict']['verdict']=='COMPLET';second.append(result)
  assert before==code_hashes();atomic(directory/'second-playbook.json',{'cases':second,'engine_before':before,'engine_after':code_hashes(),'unchanged':True})
 atomic(ROOT/'evidence/latest.json',{'campaign':str(directory.relative_to(ROOT))})
 print(json.dumps({'campaign':str(directory),'cases':len(records)}),flush=True)
if __name__=='__main__':main()
