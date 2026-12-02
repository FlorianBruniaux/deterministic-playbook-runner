"""Execute the published shell blocks and check their actual artifacts."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RecordsWalkthroughTests(unittest.TestCase):
    def test_documented_commands_exercise_records_failure_and_tampering(self):
        document = (ROOT / 'docs/records-example.md').read_text()
        blocks = re.findall(r'^```sh\n(.*?)^```$', document, re.M | re.S)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ['dpr', 'worker', 'examples']:
                shutil.copytree(ROOT / name, root / name,
                                ignore=shutil.ignore_patterns('__pycache__'))
            result = subprocess.run(
                ['/bin/bash', '-e', '-c', '\n'.join(blocks)], cwd=root,
                env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1',
                     'PYTHONPATH': str(root), 'DPR_PYTHON': sys.executable},
                capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
            demos = list((root / '.dpr').glob('records.*'))
            self.assertEqual(len(demos), 1, 'walkthrough must create its own isolated run directories')
            demo = demos[0]
            self.assertEqual((demo / 'nominal/active.csv').read_text(),
                             'record_id,group_id,status,units\nA01,G1,active,2\nA02,G1,active,3\n')
            self.assertEqual(json.loads((demo / 'nominal/totals.json').read_text()),
                             {'count': 2, 'total_units': 5})
            invalid = [json.loads(line) for line in
                       (demo / 'invalid/events.jsonl').read_text().splitlines()]
            self.assertEqual(invalid[-1]['step_id'], 'R02')
            self.assertEqual(invalid[-1]['reason'], 'conflicting duplicate')
            self.assertFalse((demo / 'invalid/active.csv').exists())
            self.assertEqual(json.loads((demo / 'tampered/totals.json').read_text()),
                             {'count': 2, 'total_units': 99})
            self.assertEqual(json.loads((demo / 'tampered-result.json').read_text())['verdict'],
                             'INCOMPLET')
