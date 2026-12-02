"""The documentation check must reject a broken local target."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DocumentationCheckTests(unittest.TestCase):
    def test_resolved_reference_passes_and_missing_reference_fails(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            subprocess.run(['git', 'init', '--quiet', str(root)], check=True)
            (root / 'docs').mkdir()
            (root / 'docs/guide.md').write_text('# Guide\n')
            readme = root / 'README.md'
            readme.write_text('[Guide](docs/guide.md)\n[Site](https://example.invalid/home/news/)\n')
            subprocess.run(['git', '-C', str(root), 'add', 'README.md', 'docs/guide.md'], check=True)
            command = [sys.executable, str(ROOT / 'scripts/check_docs.py'), '--root', str(root)]
            valid = subprocess.run(command, capture_output=True, text=True, timeout=10)
            self.assertEqual(valid.returncode, 0, valid.stderr)
            readme.write_text('[Guide](docs/missing.md)\n')
            invalid = subprocess.run(command, capture_output=True, text=True, timeout=10)
            self.assertEqual(invalid.returncode, 1, invalid.stderr)
            self.assertIn('docs/missing.md', invalid.stdout)
            readme.write_text(str(Path.home() / 'private-example/document.md') + '\n')
            private = subprocess.run(command, capture_output=True, text=True, timeout=10)
            self.assertEqual(private.returncode, 1, private.stderr)
            self.assertIn('workstation path', private.stdout)
