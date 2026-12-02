"""Exercise the records contract through the confined protocol worker."""
import json
import shutil
import sys
import threading
import uuid
import tempfile
import unittest
from pathlib import Path

from dpr.approval import approve, host_key, load_approval
from dpr.compiler import compile_markdown, plan_hash
from dpr.runner import run_approved
from dpr.isolation import launch
from dpr.server import build_server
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
        self.assertEqual(events[-1]['reason'], 'conflicting duplicate')


    def test_selected_rows_cannot_be_removed_or_added(self):
        original = ROOT / 'examples/records.csv'
        seed = self.base / 'seed'
        result = run_approved(self.trust, self.digest, original, seed)
        self.assertEqual(result['verdict']['verdict'], 'COMPLET')
        for name, rows in [
            ('removed', 'record_id,group_id,status,units\nA01,G1,active,2\n'),
            ('added', 'record_id,group_id,status,units\nA01,G1,active,2\nA02,G1,active,3\nA03,G2,inactive,7\n'),
        ]:
            with self.subTest(name=name):
                run = self.base / name
                shutil.copytree(seed, run)
                (run / 'active.csv').write_text(rows)
                verdict = verify(run, result['run_id'], original,
                                 load_approval(self.trust, self.digest), host_key(self.trust))
                self.assertEqual(verdict['verdict'], 'INCOMPLET')
                self.assertEqual(verdict['reasons'], ['postcondition: R03'])

    def test_authentic_records_bundle_is_rejected_for_another_run(self):
        original = ROOT / 'examples/records.csv'
        run = self.base / 'nominal'
        result = run_approved(self.trust, self.digest, original, run)
        self.assertEqual(result['verdict']['verdict'], 'COMPLET')
        verdict = verify(run, str(uuid.uuid4()), original,
                         load_approval(self.trust, self.digest), host_key(self.trust))
        self.assertEqual(verdict['verdict'], 'INCOMPLET')
        self.assertEqual(verdict['reasons'], ['request identity'])

    def test_confined_worker_cannot_skip_record_validation(self):
        cfg = {'trust': str(self.trust), 'approval': self.digest,
               'input_path': str(ROOT / 'examples/records.csv'),
               'run_dir': str(self.base / 'order'), 'run_id': str(uuid.uuid4()),
               'control': 'synthetic-host-control'}
        server = build_server(cfg)
        broker = server.broker
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            identity = {'run_id': broker.run_id, 'input_sha256': broker.input_sha}
            broker.authorize('R01')
            broker.request({**identity, 'step_id': 'R01'})
            broker.authorize('R02')
            result = launch(
                self.base / 'scratch', server.server_port,
                [sys.executable, str(ROOT / 'worker/client.py'),
                 f'http://127.0.0.1:{server.server_port}/step',
                 json.dumps({**identity, 'step_id': 'R03'})], {}, self.base / 'profiles')
            self.assertEqual(result['code'], 0, result['err'])
            response = json.loads(result['out'])
            self.assertEqual(response['http'], 409)
            self.assertTrue(response['response']['refused_before_action'])
            self.assertEqual(broker.completed, ['R01'])
            self.assertFalse((self.base / 'order/active.csv').exists())
        finally:
            server.shutdown()
            thread.join(timeout=5)
            server.server_close()
            broker.close()

    def test_empty_selections_complete_with_zero_totals(self):
        for name, rows in [
            ('header', 'record_id,group_id,status,units\n'),
            ('inactive', 'record_id,group_id,status,units\nA01,G1,inactive,2\n'),
        ]:
            with self.subTest(name=name):
                original = self.base / (name + '.csv')
                original.write_text(rows)
                run = self.base / name
                result = run_approved(self.trust, self.digest, original, run)
                self.assertEqual(result['verdict']['verdict'], 'COMPLET')
                self.assertEqual((run / 'active.csv').read_text(),
                                 'record_id,group_id,status,units\n')
                self.assertEqual(json.loads((run / 'totals.json').read_text()),
                                 {'count': 0, 'total_units': 0})

    def test_invalid_record_fields_stop_before_selection(self):
        for name, rows in [
            ('status', 'record_id,group_id,status,units\nA01,G1,other,2\n'),
            ('units', 'record_id,group_id,status,units\nA01,G1,active,-2\n'),
            ('group', 'record_id,group_id,status,units\nA01,,active,2\n'),
            ('columns', 'group_id,record_id,status,units\nG1,A01,active,2\n'),
        ]:
            with self.subTest(name=name):
                original = self.base / (name + '.csv')
                original.write_text(rows)
                run = self.base / name
                result = run_approved(self.trust, self.digest, original, run)
                self.assertEqual(result['verdict']['verdict'], 'INCOMPLET')
                self.assertEqual(result['terminal'], 'failed')
                self.assertFalse((run / 'active.csv').exists())
                events = [json.loads(line) for line in (run / 'events.jsonl').read_text().splitlines()]
                self.assertEqual(events[-1]['step_id'], 'R02')
                self.assertEqual(events[-1]['validation'], 'FAILED')
