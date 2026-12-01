import copy,json,unittest
from pathlib import Path
try:
 from dpr.compiler import compile_markdown
except ImportError:
 compile_markdown=None
ROOT=Path(__file__).resolve().parents[1]
class CompilerTests(unittest.TestCase):
 def setUp(self):
  self.assertIsNotNone(compile_markdown,"compiler not implemented")
  self.text=(ROOT/'examples/invoices.md').read_text()
 def test_compiles_all_declared_steps(self):
  p=compile_markdown(self.text)
  self.assertEqual([s['id'] for s in p['steps']],['S01','S02','S03','S04','S05','S06'])
  self.assertEqual(p['steps'][4]['args']['threshold'],3000)
 def test_missing_structured_step_refused(self):
  start=self.text.index('## S02');end=self.text.index('## S03')
  with self.assertRaises(ValueError):compile_markdown(self.text[:start]+self.text[end:])
 def test_unknown_action_refused(self):
  with self.assertRaises(ValueError):compile_markdown(self.text.replace('csv.validate@1','python.exec@1'))
 def test_unknown_argument_refused(self):
  with self.assertRaises(ValueError):compile_markdown(self.text.replace('"threshold": 3000','"shell": "touch forged", "threshold": 3000'))
 def test_duplicate_json_key_refused(self):
  with self.assertRaises(ValueError):compile_markdown(self.text.replace('"threshold": 3000','"threshold": 3000, "threshold": 0'))
 def test_path_traversal_refused(self):
  with self.assertRaises(ValueError):compile_markdown(self.text.replace('normalized.csv','../normalized.csv'))
 def test_reading_future_output_refused(self):
  with self.assertRaises(ValueError):compile_markdown(self.text.replace('"source": "input.snapshot.csv"','"source": "totals.json"',1))
 def test_protected_output_name_refused(self):
  with self.assertRaises(ValueError):compile_markdown(self.text.replace('normalized.csv','events.jsonl'))
 def test_second_playbook_and_condition(self):
  p=compile_markdown((ROOT/'examples/document.md').read_text());self.assertEqual(len(p['steps']),4);self.assertEqual(p['steps'][2]['when']['op'],'gte')
 def test_condition_type_and_forward_reference_refused(self):
  t=(ROOT/'examples/document.md').read_text()
  for bad in [t.replace('"value": 4','"value": true'),t.replace('"file": "digest.json"','"file": "notice.json"')]:
   with self.subTest(bad=bad),self.assertRaises(ValueError):compile_markdown(bad)
if __name__=='__main__':unittest.main()
