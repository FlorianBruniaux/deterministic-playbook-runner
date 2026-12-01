import json,tempfile,unittest,uuid
from pathlib import Path
try:
    from dpr.approval import approve,load_approval,host_key
    from dpr.compiler import compile_markdown,plan_hash
    from dpr.broker import Broker
    from dpr.verifier import verify
except ImportError:
    Broker=None
ROOT=Path(__file__).resolve().parents[1]

class SecurityTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(Broker,'broker not implemented')
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name);self.trust=self.base/'trust';self.source=self.base/'playbook.md'
        self.source.write_bytes((ROOT/'examples/invoices.md').read_bytes())
        digest=approve(self.source,self.trust,plan_hash(compile_markdown(self.source.read_text())))
        self.approval=load_approval(self.trust,digest);self.key=host_key(self.trust)
        self.run=self.base/'run';self.identifier=str(uuid.uuid4());self.original=ROOT/'examples/invoices.csv'
        self.b=Broker(self.run,self.original,self.identifier,self.key,self.approval)
    def payload(self,step):return {'run_id':self.identifier,'input_sha256':self.b.input_sha,'step_id':step}
    def complete(self):
        for s in self.approval['plan']['steps']:
            self.b.authorize(s['id']);self.assertEqual(self.b.request(self.payload(s['id']))['validation'],'OK')
    def test_real_completion_and_tampered_output_rejected(self):
        self.complete();self.assertEqual(verify(self.run,self.identifier,self.original,self.approval,self.key)['verdict'],'COMPLET')
        (self.run/'totals.json').write_text('{"count":3,"total_cents":0}')
        self.assertEqual(verify(self.run,self.identifier,self.original,self.approval,self.key)['verdict'],'INCOMPLET')
    def test_out_of_order_and_arbitrary_results_refused(self):
        for payload in [self.payload('S04'),{**self.payload('S01'),'outputs':{}}]:
            with self.assertRaises(ValueError):self.b.request(payload)
        self.assertFalse((self.run/'input.snapshot.csv').exists())
    def test_authentication_rejects_coherent_forgery(self):
        self.complete();events=[json.loads(l) for l in (self.run/'events.jsonl').read_text().splitlines()]
        for e in events:e['auth']='0'*64
        (self.run/'events.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
        self.assertIn('receipt authentication',verify(self.run,self.identifier,self.original,self.approval,self.key)['reasons'])
    def test_authentic_old_bundle_is_not_current_run(self):
        self.complete();self.assertIn('request identity',verify(self.run,str(uuid.uuid4()),self.original,self.approval,self.key)['reasons'])
    def test_source_change_invalidates_approval(self):
        self.source.write_text(self.source.read_text()+'changed\n')
        with self.assertRaises(ValueError):load_approval(self.trust,self.approval['digest'])
    def test_missing_or_forged_approval_refused(self):
        with self.assertRaises((ValueError,OSError)):load_approval(self.trust,'0'*64)
        p=self.trust/'approvals'/(self.approval['digest']+'.json');m=json.loads(p.read_text());m['auth']='0'*64;p.write_text(json.dumps(m))
        with self.assertRaises(ValueError):load_approval(self.trust,self.approval['digest'])
    def test_crash_pending_effect_reconciled_without_rewrite(self):
        original=self.b.append
        def crash(step,phase,*args,**kw):
            if step=='S03' and phase=='result':raise RuntimeError('simulated lost process')
            return original(step,phase,*args,**kw)
        self.b.append=crash
        for s in ['S01','S02']:
            self.b.authorize(s);self.b.request(self.payload(s))
        self.b.authorize('S03')
        with self.assertRaises(RuntimeError):self.b.request(self.payload('S03'))
        artifact=self.run/'normalized.csv';before=artifact.stat().st_mtime_ns
        self.b.close()
        restarted=Broker(self.run,self.original,self.identifier,self.key,self.approval)
        self.assertEqual(restarted.reconcile(),{'status':'RECONCILED','step_id':'S03'})
        self.assertEqual(artifact.stat().st_mtime_ns,before)
    def test_invalid_input_has_signed_failure_and_stops(self):
        run=self.base/'invalid';b=Broker(run,ROOT/'examples/conflicting.csv',str(uuid.uuid4()),self.key,self.approval)
        for step in ['S01','S02']:
            b.authorize(step);result=b.request({'run_id':b.run_id,'input_sha256':b.input_sha,'step_id':step})
        self.assertEqual(result['validation'],'FAILED')
        with self.assertRaises(ValueError):b.authorize('S03')
        self.assertFalse((run/'normalized.csv').exists())
    def test_approval_requires_exact_review_digest(self):
        with self.assertRaises(ValueError):approve(self.source,self.trust,'0'*64)
    def test_concurrent_broker_refused_for_same_run(self):
        with self.assertRaises((ValueError,BlockingIOError)):
            Broker(self.run,self.original,self.identifier,self.key,self.approval)
if __name__=='__main__':unittest.main()
