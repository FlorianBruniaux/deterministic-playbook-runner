import json,tempfile,unittest,uuid
from pathlib import Path
try:
 from dpr.approval import approve
 from dpr.compiler import compile_markdown,plan_hash
 from dpr.runner import run_approved
except ImportError:run_approved=None
ROOT=Path(__file__).resolve().parents[1]
class RunnerTests(unittest.TestCase):
 def setUp(self):
  self.assertIsNotNone(run_approved,'runner not implemented');self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.base=Path(self.tmp.name)
 def test_second_playbook_true_and_false_without_engine_changes(self):
  source=ROOT/'examples/document.md';trust=self.base/'trust';digest=approve(source,trust,plan_hash(compile_markdown(source.read_text())))
  for fixture,notice in [('document.txt',True),('tiny.txt',False)]:
   run=self.base/fixture;result=run_approved(trust,digest,ROOT/'examples'/fixture,run)
   self.assertEqual(result['verdict']['verdict'],'COMPLET');self.assertEqual((run/'notice.json').exists(),notice)
   events=[json.loads(l) for l in (run/'events.jsonl').read_text().splitlines()]
   self.assertEqual(len(events),8);self.assertEqual(events[5]['validation'],'OK' if notice else 'NOT_APPLICABLE')
 def test_forward_start_refused_before_effect(self):
  source=ROOT/'examples/invoices.md';trust=self.base/'trust';digest=approve(source,trust,plan_hash(compile_markdown(source.read_text())))
  result=run_approved(trust,digest,ROOT/'examples/invoices.csv',self.base/'jump',start_at='S04')
  self.assertEqual(result['terminal'],'ready');self.assertEqual(result['verdict']['verdict'],'INCOMPLET');self.assertFalse((self.base/'jump/input.snapshot.csv').exists())
 def test_invalid_stops_after_validation(self):
  source=ROOT/'examples/invoices.md';trust=self.base/'trust';digest=approve(source,trust,plan_hash(compile_markdown(source.read_text())))
  run=self.base/'bad';result=run_approved(trust,digest,ROOT/'examples/conflicting.csv',run)
  self.assertEqual(result['terminal'],'failed');self.assertFalse((run/'normalized.csv').exists())
 def test_foreign_resume_checkpoint_refused(self):
  from dpr.runner import Runner
  from dpr.server import build_server
  from dpr.approval import load_approval
  import threading
  source=ROOT/'examples/document.md';trust=self.base/'trust';digest=approve(source,trust,plan_hash(compile_markdown(source.read_text())));approval=load_approval(trust,digest)
  run=self.base/'resume';cfg={'trust':str(trust),'approval':digest,'input_path':str(ROOT/'examples/document.txt'),'run_dir':str(run),'run_id':str(uuid.uuid4()),'control':'synthetic-control'}
  server=build_server(cfg);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
  cfg.update(url=f'http://127.0.0.1:{server.server_port}',input_sha256=server.broker.input_sha)
  (run/'checkpoint.json').write_text(json.dumps({'run_id':'old','input_sha256':cfg['input_sha256'],'approval':digest,'index':0,'step_id':'D01'}))
  with self.assertRaises(ValueError):Runner(cfg,approval,lambda _:self.fail('worker must not launch')).execute(resume=True)
  self.assertFalse((run/'document.snapshot.txt').exists())
if __name__=='__main__':unittest.main()
