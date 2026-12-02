"""Malformed proof bundles must yield a structured refusal, never a traceback."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from dpr.approval import approve, host_key, load_approval
from dpr.compiler import compile_markdown, plan_hash
from dpr.runner import run_approved
from dpr.verifier import verify

ROOT = Path(__file__).resolve().parents[1]
MALFORMED = [None, [], 'receipt', 42, False]


class VerifierReceiptTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.trust = self.base / 'trust'
        self.source = ROOT / 'examples/document.md'
        self.digest = approve(self.source, self.trust,
                              plan_hash(compile_markdown(self.source.read_text())))
        self.original = ROOT / 'examples/document.txt'
        self.run = self.base / 'run'
        result = run_approved(self.trust, self.digest, self.original, self.run)
        self.assertEqual(result['verdict']['verdict'], 'COMPLET')
        self.run_id = result['run_id']

    def test_api_refuses_non_object_receipts_without_raising(self):
        approval = load_approval(self.trust, self.digest)
        key = host_key(self.trust)
        for value in MALFORMED:
            with self.subTest(value=value):
                (self.run / 'events.jsonl').write_text(json.dumps(value) + '\n')
                try:
                    result = verify(self.run, self.run_id, self.original, approval, key)
                except Exception as error:
                    self.fail(f'verification must return INCOMPLET, raised {type(error).__name__}')
                self.assertEqual(result['verdict'], 'INCOMPLET')
                self.assertEqual(result['reasons'], ['invalid receipt structure'])

    def test_cli_returns_json_and_exit_two_for_malformed_receipts(self):
        for value in MALFORMED + [{}]:
            with self.subTest(value=value):
                (self.run / 'events.jsonl').write_text(json.dumps(value) + '\n')
                result = subprocess.run(
                    [sys.executable, '-m', 'dpr', '--trust', str(self.trust), 'verify',
                     self.digest, str(self.run), '--run-id', self.run_id,
                     '--input', str(self.original)],
                    cwd=ROOT, capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stderr, '')
                verdict = json.loads(result.stdout)
                self.assertEqual(verdict['verdict'], 'INCOMPLET')
                self.assertTrue(verdict['reasons'])
