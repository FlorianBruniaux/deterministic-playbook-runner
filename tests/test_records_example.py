"""Exercise the records contract through the confined protocol worker."""
import json
import tempfile
import unittest
from pathlib import Path

from dpr.approval import approve, host_key, load_approval
from dpr.compiler import compile_markdown, plan_hash
from dpr.runner import run_approved
from dpr.verifier import verify

ROOT = Path(__file__).resolve().parents[1]


class RecordsExampleTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.trust = self.base / 'trust'
        source = ROOT / 'examples/records.md'
        self.digest = approve(source, self.trust, plan_hash(compile_markdown(source.read_text())))

    def test_distinct_records_survive_and_modified_total_is_rejected(self):
        original = ROOT / 'examples/records.csv'
        run = self.base / 'nominal'
        result = run_approved(self.trust, self.digest, original, run)
        self.assertEqual(result['verdict']['verdict'], 'COMPLET')
        self.assertEqual((run / 'active.csv').read_text(),
                         'record_id,group_id,status,units\nA01,G1,active,2\nA02,G1,active,3\n')
        self.assertEqual(json.loads((run / 'totals.json').read_text()),
                         {'count': 2, 'total_units': 5})
        events = [json.loads(line) for line in (run / 'events.jsonl').read_text().splitlines()]
        self.assertEqual(len(events), 10)
        self.assertEqual([e['step_id'] for e in events if e['phase'] == 'result'],
                         ['R01', 'R02', 'R03', 'R04', 'R05'])
        (run / 'totals.json').write_text('{"count":2,"total_units":99}')
        verdict = verify(run, result['run_id'], original,
                         load_approval(self.trust, self.digest), host_key(self.trust))
        self.assertEqual(verdict['verdict'], 'INCOMPLET')

    def test_conflicting_record_stops_before_selection(self):
        run = self.base / 'conflicting'
        result = run_approved(self.trust, self.digest,
                              ROOT / 'examples/records-conflicting.csv', run)
        self.assertEqual(result['terminal'], 'failed')
        self.assertEqual(result['verdict']['verdict'], 'INCOMPLET')
        self.assertFalse((run / 'active.csv').exists())
        self.assertFalse((run / 'totals.json').exists())
        events = [json.loads(line) for line in (run / 'events.jsonl').read_text().splitlines()]
        self.assertEqual(events[-1]['step_id'], 'R02')
        self.assertEqual(events[-1]['validation'], 'FAILED')
