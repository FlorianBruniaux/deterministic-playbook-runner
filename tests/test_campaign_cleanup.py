"""Exercise real broker evidence while injecting shutdown transport failure."""
import http.client
import platform
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from dpr.approval import approve, load_approval
from dpr.compiler import compile_markdown, plan_hash
from scripts import campaign


@unittest.skipUnless(platform.system() == 'Darwin', 'mandatory Seatbelt requires macOS')
class CampaignCleanupTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.trust = self.base / 'trust'
        source = campaign.ROOT / 'examples/invoices.md'
        digest = approve(source, self.trust, plan_hash(compile_markdown(source.read_text())))
        self.approval = load_approval(self.trust, digest)
        self.seed = campaign.run_case(
            {'case': 'nominal-protocol', 'worker': 'protocol', 'expected': 'COMPLET'},
            self.trust, self.approval, str(self.base / 'cases'), None, {})

    def test_disconnect_after_shutdown_preserves_completed_supplement(self):
        original = campaign.api

        def disconnected(url, endpoint, data, control):
            if endpoint == '/shutdown':
                try:
                    original(url, endpoint, data, control)
                except http.client.RemoteDisconnected:
                    pass
                raise http.client.RemoteDisconnected('injected lost shutdown response')
            return original(url, endpoint, data, control)

        with patch.object(campaign, 'api', side_effect=disconnected):
            record = campaign.supplement(self.seed, self.trust, self.approval,
                                         str(self.base / 'cases'), {})
        self.assertEqual(record['forgery']['reasons'], ['receipt authentication'])
        self.assertEqual(record['protected_before'], record['protected_after'])
        self.assertTrue((Path(record['run']) / 'supplement-result.json').is_file())
        denied = [item for item in record['observations'] if 'access' in item or 'copy' in item]
        self.assertTrue(denied)
        self.assertTrue(all(item.get('denied') for item in denied))

    def test_shutdown_disconnect_does_not_replace_primary_failure(self):
        def failing(url, endpoint, data, control):
            if endpoint == '/shutdown':
                raise http.client.RemoteDisconnected('injected cleanup failure')
            raise ValueError('primary authorization failure')

        with patch.object(campaign, 'api', side_effect=failing):
            with self.assertRaisesRegex(ValueError, 'primary authorization failure'):
                campaign.supplement(self.seed, self.trust, self.approval,
                                    str(self.base / 'cases'), {})
