import json,tempfile,unittest,uuid
from pathlib import Path
from unittest.mock import patch
from dpr.approval import approve,load_approval,host_key
from dpr.compiler import compile_markdown,plan_hash
from dpr.broker import Broker
from dpr.checks import validate
from dpr.cli import draft
from dpr.io import sha
from dpr.runner import run_approved
try:
 from dpr.runner import controller_ownership
except ImportError:controller_ownership=None
ROOT=Path(__file__).resolve().parents[1]
def markdown(steps):
 return '# Test\n\n```dpr-playbook\n'+json.dumps({'schema':1,'id':'test','steps':[s['id'] for s in steps]})+'\n```\n'+''.join('## '+s['id']+' Test\n```dpr-step\n'+json.dumps(s)+'\n```\n' for s in steps)
class ReviewRegressions(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.base=Path(self.tmp.name);self.trust=self.base/'trust';self.source=self.base/'source.md'
 def broker(self,text=None):
  self.source.write_text(text or (ROOT/'examples/invoices.md').read_text());digest=approve(self.source,self.trust,plan_hash(compile_markdown(self.source.read_text())));a=load_approval(self.trust,digest);b=Broker(self.base/'run',ROOT/'examples/invoices.csv',str(uuid.uuid4()),host_key(self.trust),a);self.addCleanup(b.close);return b
 def request(self,b,step):
  b.authorize(step);return b.request({'run_id':b.run_id,'input_sha256':b.input_sha,'step_id':step})
 def test_source_drift_refused_before_next_effect(self):
  b=self.broker();self.request(b,'S01');self.source.write_text(self.source.read_text()+'changed prose\n')
  with self.assertRaises(ValueError):self.request(b,'S02')
  self.assertEqual(len(b.events),2)
 def test_protected_filename_aliases_refused(self):
  text=(ROOT/'examples/invoices.md').read_text()
  for alias in ['RESULT.JSON','Events.Jsonl','Checkpoint.JSON']:
   with self.subTest(alias=alias),self.assertRaises(ValueError):compile_markdown(text.replace('normalized.csv',alias))
 def test_output_alias_collisions_refused(self):
  text=(ROOT/'examples/invoices.md').read_text()
  with self.assertRaises(ValueError):compile_markdown(text.replace('normalized.csv','INPUT.SNAPSHOT.CSV'))
 def test_all_h2_headings_must_be_structured_steps(self):
  text=(ROOT/'examples/invoices.md').read_text()
  for heading in ['## vérifier la livraison',' ## Extra obligations','##  S07 extra']:
   with self.subTest(heading=heading),self.assertRaises(ValueError):compile_markdown(text+'\n'+heading+'\nCheck every file.\n')
 def test_report_decision_requires_declared_prior_output(self):
  text=(ROOT/'examples/invoices.md').read_text()
  with self.assertRaises(ValueError):compile_markdown(text.replace('"decision": "decision.json"','"decision": "untracked.json"'))
 def test_postconditions_preserve_json_types_and_reject_duplicate_keys(self):
  step={'id':'J01','action':'json.emit@1','args':{'target':'out.json','value':{'passed':True}},'when':None};context={'run':self.base,'input':ROOT/'examples/invoices.csv','prior':[]}
  for bad in ['{"passed":1}','{"passed":false,"passed":true}']:
   (self.base/'out.json').write_text(bad)
   with self.subTest(bad=bad),self.assertRaises(ValueError):validate(step,context)
 def test_dependent_false_branches_do_not_read_missing_action_inputs(self):
  steps=[{'id':'D01','action':'files.snapshot@1','args':{'snapshot':'s.txt','digest':'s.sha'}},{'id':'D02','action':'files.digest@1','args':{'source':'s.txt','target':'digest.json'}},{'id':'D03','action':'json.emit@1','args':{'target':'conditional.json','value':{'data':'x'}},'when':{'file':'digest.json','field':'bytes','op':'gt','value':1000}},{'id':'D04','action':'files.digest@1','args':{'source':'conditional.json','target':'conditional-digest.json'},'when':{'file':'digest.json','field':'bytes','op':'gt','value':1000}}]
  b=self.broker(markdown(steps))
  for s in ['D01','D02','D03','D04']:self.request(b,s)
  self.assertEqual(b.completed,['D01','D02','D03','D04']);self.assertEqual(b.events[-1]['validation'],'NOT_APPLICABLE');self.assertFalse((b.run/'conditional-digest.json').exists())
 def test_snapshot_guard_input_hash_is_attested(self):
  steps=[{'id':'D01','action':'files.snapshot@1','args':{'snapshot':'s.txt','digest':'s.sha'}},{'id':'D02','action':'files.digest@1','args':{'source':'s.txt','target':'digest.json'}},{'id':'D03','action':'files.snapshot@1','args':{'snapshot':'again.txt','digest':'again.sha'},'when':{'file':'digest.json','field':'bytes','op':'gt','value':1000}}]
  b=self.broker(markdown(steps))
  for s in ['D01','D02','D03']:self.request(b,s)
  self.assertEqual(b.events[-1]['inputs'],{'digest.json':sha((b.run/'digest.json').read_bytes())})
 def test_partial_storage_failure_stays_uncertain_without_failed_receipt(self):
  from dpr import operations
  b=self.broker();real=operations.atomic
  def fail_second(path,value):
   if path.name=='input.sha256':raise OSError('injected disk failure after snapshot')
   return real(path,value)
  with patch('dpr.operations.atomic',fail_second):
   with self.assertRaises(ValueError) as failure:self.request(b,'S01')
  self.assertEqual(failure.exception.phase,'effect');self.assertTrue((b.run/'input.snapshot.csv').exists());self.assertEqual(len(b.events),1);self.assertEqual(b.pending,'S01');self.assertEqual(b.reconcile()['status'],'UNCERTAIN')
 def test_failure_phase_is_bound_to_the_request_exception(self):
  b=self.broker()
  try:b.request({'run_id':'wrong'})
  except ValueError as error:failure=error
  b.action_phase='effect'
  self.assertEqual(getattr(failure,'phase',None),'admission')
 def test_controller_lock_prevents_overwriting_registered_request(self):
  self.assertIsNotNone(controller_ownership,'controller ownership not implemented');b=self.broker();reference=self.trust/'requests'/('unused.json');reference.parent.mkdir(exist_ok=True);reference.write_text('registered identity')
  with controller_ownership(self.trust,self.base/'other-run'):
   with self.assertRaises(ValueError):run_approved(self.trust,b.approval['digest'],ROOT/'examples/invoices.csv',self.base/'other-run')
  self.assertEqual(reference.read_text(),'registered identity');self.assertFalse((self.base/'other-run').exists())
 def test_draft_preserves_preamble_obligations(self):
  result=draft('# Audit\nNever mutate the original.\n\n## Read files\nCheck every file.\n')
  self.assertIn('Never mutate the original.',result);self.assertIn('Check every file.',result)
if __name__=='__main__':unittest.main()
