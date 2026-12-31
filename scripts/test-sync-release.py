#!/usr/bin/env python3
"""Regression checks for Teleaf & Teleaf TUI Scoop release synchronization."""
import copy
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('sync_release', Path(__file__).with_name('sync-release.py'))
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


def fixture(version='0.5.0'):
    desktop_zip = f'teleaf-{version}-windows-x86_64.zip'
    tui_zip = f'teleaf-tui-{version}-windows-x86_64.zip'
    d_hash = hashlib.sha256(b'desktop-zip').hexdigest()
    t_hash = hashlib.sha256(b'tui-zip').hexdigest()
    sums = f'{d_hash}  {desktop_zip}\n{t_hash}  {tui_zip}\n'
    desktop_manifest = json.dumps({
        'version': version,
        'description': 'Lightweight native Telegram desktop client',
        'homepage': sync.BASE,
        'license': 'MIT',
        'architecture': {'64bit': {
            'url': f'{sync.BASE}/releases/download/v{version}/{desktop_zip}',
            'hash': d_hash,
        }},
        'bin': 'teleaf.exe',
        'shortcuts': [['teleaf.exe', 'Teleaf']],
    }, indent=4)
    tui_manifest = json.dumps({
        'version': version,
        'description': 'Lightweight Telegram terminal client with inline media and mouse controls',
        'homepage': sync.BASE,
        'license': 'MIT',
        'architecture': {'64bit': {
            'url': f'{sync.BASE}/releases/download/v{version}/{tui_zip}',
            'hash': t_hash,
        }},
        'bin': 'teleaf-tui.exe',
    }, indent=4)
    release = {
        'tag_name': 'v' + version,
        'draft': False,
        'prerelease': False,
        'assets': [
            {'name': desktop_zip, 'browser_download_url': f'{sync.BASE}/releases/download/v{version}/{desktop_zip}', 'digest': 'sha256:' + d_hash},
            {'name': tui_zip, 'browser_download_url': f'{sync.BASE}/releases/download/v{version}/{tui_zip}', 'digest': 'sha256:' + t_hash},
            {'name': 'teleaf.json', 'browser_download_url': f'{sync.BASE}/releases/download/v{version}/teleaf.json'},
            {'name': 'teleaf-tui.json', 'browser_download_url': f'{sync.BASE}/releases/download/v{version}/teleaf-tui.json'},
            {'name': 'SHA256SUMS', 'browser_download_url': f'{sync.BASE}/releases/download/v{version}/SHA256SUMS'},
        ],
    }
    payloads = {
        sync.LATEST: json.dumps(release),
        f'{sync.BASE}/releases/download/v{version}/teleaf.json': desktop_manifest,
        f'{sync.BASE}/releases/download/v{version}/teleaf-tui.json': tui_manifest,
        f'{sync.BASE}/releases/download/v{version}/SHA256SUMS': sums,
    }
    return release, payloads


class ScoopSyncTests(unittest.TestCase):
    def test_syncs_both_teleaf_and_teleaf_tui_and_is_idempotent(self):
        _, payloads = fixture()
        with tempfile.TemporaryDirectory() as folder:
            bucket = Path(folder) / 'bucket'
            self.assertTrue(sync.sync(payloads.__getitem__, bucket))
            self.assertEqual(json.loads((bucket / 'teleaf.json').read_text())['bin'], 'teleaf.exe')
            self.assertEqual(json.loads((bucket / 'teleaf-tui.json').read_text())['bin'], 'teleaf-tui.exe')
            self.assertFalse(sync.sync(payloads.__getitem__, bucket))

    def test_corrupted_digest_or_shortcuts_preserves_existing_manifests(self):
        release, payloads = fixture()
        with tempfile.TemporaryDirectory() as folder:
            bucket = Path(folder) / 'bucket'
            bucket.mkdir()
            (bucket / 'teleaf.json').write_text('old-desktop\n')
            (bucket / 'teleaf-tui.json').write_text('old-tui\n')
            bad_release = copy.deepcopy(release)
            bad_release['assets'][1]['digest'] = 'sha256:' + '0' * 64
            bad_payloads = dict(payloads, **{sync.LATEST: json.dumps(bad_release)})
            with self.assertRaises(ValueError):
                sync.sync(bad_payloads.__getitem__, bucket)
            self.assertEqual((bucket / 'teleaf.json').read_text(), 'old-desktop\n')
            self.assertEqual((bucket / 'teleaf-tui.json').read_text(), 'old-tui\n')


if __name__ == '__main__':
    unittest.main()
