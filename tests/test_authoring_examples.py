"""Run the documented French contract against literal business expectations."""
import json
import tempfile
import unittest
from pathlib import Path

from dpr.approval import approve
from dpr.compiler import compile_markdown, plan_hash
from dpr.runner import run_approved

ROOT = Path(__file__).resolve().parents[1]


class AuthoringExampleTests(unittest.TestCase):
    def test_commented_contract_counts_bytes_and_covers_each_notice_branch(self):
        source = ROOT / 'examples/document.fr.md'
        self.assertTrue(source.is_file(), 'the French authoring example is missing')
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            digest = approve(source, base / 'trust', plan_hash(compile_markdown(source.read_text())))
            for name, raw, expected_notice in [('three', b'abc', False), ('four', b'abcd', True),
                                               ('utf8', 'éé'.encode(), True), ('empty', b'', False)]:
                with self.subTest(name=name):
                    original = base / (name + '.txt')
                    original.write_bytes(raw)
                    run = base / name
                    result = run_approved(base / 'trust', digest, original, run)
                    self.assertEqual(result['verdict']['verdict'], 'COMPLET')
                    self.assertEqual(original.read_bytes(), raw)
                    self.assertEqual((run / 'document.snapshot.txt').read_bytes(), raw)
                    self.assertEqual(json.loads((run / 'digest.json').read_text())['bytes'], len(raw))
                    self.assertEqual((run / 'notice.json').exists(), expected_notice)
                    if expected_notice:
                        self.assertEqual(json.loads((run / 'notice.json').read_text()),
                                         {'reason': 'document has at least four bytes'})
                    events = [json.loads(line) for line in (run / 'events.jsonl').read_text().splitlines()]
                    self.assertEqual(len(events), 8)
                    self.assertEqual(events[5]['validation'], 'OK' if expected_notice else 'NOT_APPLICABLE')
