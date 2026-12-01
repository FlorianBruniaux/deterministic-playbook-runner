import json,tempfile,unittest
from pathlib import Path
try:
 from dpr.compiler import compile_markdown
 from dpr.operations import execute
 from dpr.checks import validate
except ImportError:
 execute=None
ROOT=Path(__file__).resolve().parents[1]
class OperationTests(unittest.TestCase):
 def setUp(self):self.assertIsNotNone(execute,"operations not implemented")
 def test_invoice_outputs_and_independent_check_catches_mutation(self):
  with tempfile.TemporaryDirectory() as d:
   c={'run':Path(d),'input':ROOT/'examples/invoices.csv','prior':[]}
   for s in compile_markdown((ROOT/'examples/invoices.md').read_text())['steps']:
    execute(s,c);out=validate(s,c);c['prior']+=list(out)
   self.assertEqual(json.loads((c['run']/'totals.json').read_text()),{'count':3,'total_cents':3575})
   self.assertEqual((c['run']/'normalized.csv').read_text(),'id,status,amount_cents\nF001,paid,1050\nF002,paid,2000\nF004,paid,525\n')
   (c['run']/'totals.json').write_text('{"count":3,"total_cents":0}')
   with self.assertRaises(ValueError):validate(compile_markdown((ROOT/'examples/invoices.md').read_text())['steps'][3],c)
 def test_conflicting_rows_refuse_validation(self):
  with tempfile.TemporaryDirectory() as d:
   c={'run':Path(d),'input':ROOT/'examples/conflicting.csv','prior':[]};steps=compile_markdown((ROOT/'examples/invoices.md').read_text())['steps'];execute(steps[0],c)
   with self.assertRaises(ValueError):execute(steps[1],c)
if __name__=='__main__':unittest.main()
