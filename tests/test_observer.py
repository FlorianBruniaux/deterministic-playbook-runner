import tempfile,unittest,uuid
from pathlib import Path
from dpr.approval import approve,load_approval
from dpr.compiler import compile_markdown,plan_hash
from dpr.runner import run_approved
from scripts.campaign import run_case
from scripts.reverify import inspect
try:
 from scripts.reverify import verify_second
except ImportError:verify_second=None
ROOT=Path(__file__).resolve().parents[1]
class ObserverTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.base=Path(self.tmp.name);self.trust=self.base/'trust';source=ROOT/'examples/invoices.md';digest=approve(source,self.trust,plan_hash(compile_markdown(source.read_text())));self.approval=load_approval(self.trust,digest)
 def test_unattempted_negative_case_is_not_counted_as_executed(self):
  case={'case':'order','worker':'protocol','fault':'order','fault_step':'S01','expected':'INCOMPLET'}
  record=run_case(case,self.trust,self.approval,str(self.base/'cases'),None,{})
  (Path(record['run'])/'worker-processes.jsonl').unlink()
  self.assertTrue(inspect(record,self.trust)['errors'])
 def test_expected_verdict_comes_from_preregistration_not_result_record(self):
  r=run_approved(self.trust,self.approval['digest'],ROOT/'examples/invoices.csv',self.base/'nominal')
  record={**r,'case':'order','expected':'COMPLET','host_exit':0,'worker':'protocol'}
  self.assertTrue(inspect(record,self.trust)['errors'])
 def test_empty_second_playbook_evidence_is_not_coverage(self):
  self.assertIsNotNone(verify_second,'second playbook coverage not implemented')
  self.assertTrue(verify_second({'cases':[]},self.trust))
if __name__=='__main__':unittest.main()
