#!/usr/bin/env python3
"""Copy the latest stable Teleaf and Teleaf TUI manifests after checking release checksums."""
import json
import os
import re
import urllib.request
from pathlib import Path

REPOSITORY = 'YoisakiKnd/teleaf'
BASE = f'https://github.com/{REPOSITORY}'
LATEST = f'https://api.github.com/repos/{REPOSITORY}/releases/latest'
BUCKET_DIR = Path(__file__).resolve().parents[1] / 'bucket'

PACKAGES = (
    ('teleaf', 'teleaf.json', 'teleaf.exe', [['teleaf.exe', 'Teleaf']]),
    ('teleaf-tui', 'teleaf-tui.json', 'teleaf-tui.exe', None),
)


def fetch(url):
    headers = {'User-Agent': 'teleaf-scoop-bucket'}
    # Authenticate only the fixed API endpoint, never redirected asset downloads.
    if url == LATEST and os.environ.get('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode('utf-8')


def validate_package(tag, assets, checksums, prefix, manifest_asset, expected_bin, expected_shortcuts, fetcher):
    version = tag[1:]
    filename = f'{prefix}-{version}-windows-x86_64.zip'
    package = assets[filename]
    manifest_info = assets[manifest_asset]
    expected_manifest_url = f'{BASE}/releases/download/{tag}/{manifest_asset}'
    if manifest_info['browser_download_url'] != expected_manifest_url:
        raise ValueError(f'Unexpected manifest URL for {manifest_asset}')
    manifest = json.loads(fetcher(manifest_info['browser_download_url']))
    match = re.search(r'^([a-f0-9]{64})\s+' + re.escape(filename) + r'$', checksums, re.MULTILINE)
    if not match:
        raise ValueError(f'Windows package {filename} is missing from SHA256SUMS')
    digest = match[1]
    if package.get('digest') and package['digest'] != 'sha256:' + digest:
        raise ValueError(f'SHA256SUMS differs from the GitHub asset digest for {filename}')
    architecture = manifest['architecture']['64bit']
    expected_url = f'{BASE}/releases/download/{tag}/{filename}'
    if (
        manifest['version'] != version
        or manifest['homepage'] != BASE
        or manifest.get('license') != 'MIT'
        or manifest['bin'] != expected_bin
        or architecture['url'] != expected_url
        or architecture['hash'] != digest
        or package['browser_download_url'] != expected_url
    ):
        raise ValueError(f'Manifest {manifest_asset} does not match the published Windows package')
    if expected_shortcuts is not None and manifest.get('shortcuts') != expected_shortcuts:
        raise ValueError(f'Manifest {manifest_asset} shortcuts mismatch')
    return json.dumps(manifest, indent=4) + '\n'


def sync(fetcher=fetch, bucket_dir=BUCKET_DIR):
    release = json.loads(fetcher(LATEST))
    tag = release['tag_name']
    if release['draft'] or release['prerelease'] or not re.fullmatch(r'v\d+\.\d+\.\d+', tag):
        raise ValueError('Expected a stable version release')
    assets = {asset['name']: asset for asset in release['assets']}
    if len(assets) != len(release['assets']):
        raise ValueError('Duplicate release asset names')
    sums_url = f'{BASE}/releases/download/{tag}/SHA256SUMS'
    if assets['SHA256SUMS']['browser_download_url'] != sums_url:
        raise ValueError('Unexpected SHA256SUMS URL')
    checksums = fetcher(sums_url)

    staged = {}
    for prefix, manifest_asset, expected_bin, expected_shortcuts in PACKAGES:
        staged[manifest_asset] = validate_package(
            tag, assets, checksums, prefix, manifest_asset, expected_bin, expected_shortcuts, fetcher
        )

    bucket_dir = Path(bucket_dir)
    bucket_dir.mkdir(parents=True, exist_ok=True)
    updated = False
    for manifest_asset, content in staged.items():
        target = bucket_dir / manifest_asset
        if target.exists() and target.read_text(encoding='utf-8') == content:
            continue
        tmp = target.with_suffix('.json.tmp')
        try:
            tmp.write_text(content, encoding='utf-8')
            tmp.replace(target)
        finally:
            tmp.unlink(missing_ok=True)
        updated = True

    if not updated:
        print(f'Teleaf & Teleaf TUI {tag[1:]} are already current')
        return False
    print(f'Updated Teleaf & Teleaf TUI to {tag[1:]}')
    return True


if __name__ == '__main__':
    sync()
